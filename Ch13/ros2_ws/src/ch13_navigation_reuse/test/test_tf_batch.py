"""Independent TF equivalence with a real in-memory articulated MuJoCo model."""
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import numpy as np
import mujoco
from scipy.spatial.transform import Rotation
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from ch13_navigation_reuse import platform_adapter as adapter
from ch13_navigation_reuse.command_gateway import ns

class Publisher:
    def __init__(self):self.rows=[]
    def publish(self,msg):self.rows.append(msg)

class TFTests(unittest.TestCase):
    def setUp(self):
        self.model=mujoco.MjModel.from_xml_string('''<mujoco><worldbody>
          <body name="root"><freejoint/><geom size=".1" mass="1"/>
            <body name="a" pos=".2 .1 .3"><joint axis="0 1 0"/><geom size=".05" mass=".1"/>
              <body name="b" pos=".3 .1 .1"><joint axis="1 0 0"/><geom size=".05" mass=".1"/></body>
            </body><body name="c" pos="0 -.2 .4"><joint axis="0 0 1"/><geom size=".05" mass=".1"/></body>
          </body><body name="other" pos="2 0 0"><geom size=".1"/></body></worldbody></mujoco>''')
        self.data=mujoco.MjData(self.model)
        self.p=SimpleNamespace(mjModel=self.model,mjData=self.data,_ch13_mujoco=mujoco)
        self.node=SimpleNamespace(manipulation=None,**{k:Publisher() for k in
            ('clock_pub','base_pub','nav_pub','joint_pub','tf_pub')})
        self.state=dict(stamp_ns=123456789,position=(0.,0.,.3),quat_xyzw=(0.,0.,0.,1.),
            body_linear=(0.,0.,0.),body_angular=(0.,0.,0.),yaw=0.,nav_linear=(0.,0.,0.),
            nav_yaw_rate=0.,joint_positions=[0.]*20,joint_velocities=[0.]*20,
            residual_quat_xyzw=(0.,0.,0.,1.))
    def test_actual_transform_order_frames_stamp_and_components(self):
        for theta in (-2.,-.3,0.,.8,2.5):
            self.data.qpos[:3]=[.1,.2,.3]
            self.data.qpos[3:7]=np.roll(Rotation.from_euler('xyz',[theta,.4,.7]).as_quat(),1)
            self.data.qpos[7:]=[theta,-theta/2,theta/3]
            mujoco.mj_kinematics(self.model,self.data)
            expected=[]
            for child in range(1,self.model.nbody):
                parent=int(self.model.body_parentid[child])
                if parent==0:continue
                rp=Rotation.from_quat(np.roll(self.data.xquat[parent],-1))
                rc=Rotation.from_quat(np.roll(self.data.xquat[child],-1))
                expected.append((self.model.body(parent).name,self.model.body(child).name,
                    rp.inv().apply(self.data.xpos[child]-self.data.xpos[parent]),(rp.inv()*rc).as_quat()))
            adapter.Platform.publish_state(self.node,self.p,self.state)
            transforms=self.node.tf_pub.rows[-1].transforms
            self.assertEqual(len(transforms),2+len(expected))
            for t,(parent,child,pos,quat) in zip(transforms[2:],expected):
                self.assertEqual((t.header.frame_id,t.child_frame_id),('reuse/'+parent,'reuse/'+child))
                self.assertEqual(ns(t.header.stamp),self.state['stamp_ns'])
                tr=t.transform.translation; qr=t.transform.rotation
                np.testing.assert_allclose([tr.x,tr.y,tr.z],pos,atol=1e-12,rtol=0)
                np.testing.assert_allclose([qr.x,qr.y,qr.z,qr.w],quat,atol=1e-12,rtol=0)
    def test_batch_rotation_conversion_count(self):
        # Two batched conversions independent of the number of eligible body edges.
        with patch.object(adapter,'Rotation',wraps=Rotation) as rotation:
            adapter.Platform.publish_state(self.node,self.p,self.state)
            self.assertEqual(rotation.from_quat.call_count,2)

if __name__=='__main__':unittest.main()
