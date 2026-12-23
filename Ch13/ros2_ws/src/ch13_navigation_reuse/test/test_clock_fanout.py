"""Actual DDS: one Clock observation, unchanged provenance, per-destination relay GID."""
import subprocess
import sys
import time
import unittest
from pathlib import Path

import rclpy
from ament_index_python.packages import get_package_prefix
from rosgraph_msgs.msg import Clock
from std_msgs.msg import String

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ch13_navigation_reuse.command_gateway import ns, set_stamp
from ch13_navigation_reuse.wire import decode

class ClockFanoutTests(unittest.TestCase):
    def exercise(self, manipulation):
        exe = get_package_prefix('ch13_reuse_wire') + '/lib/ch13_reuse_wire/ingress'
        proc = subprocess.Popen([exe] + (['--manipulation'] if manipulation else []),
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        rclpy.init()
        node = rclpy.create_node('reuse_clock_fanout_test')
        try:
            topics = ['gateway', 'navigation'] + (['vision_clock'] if manipulation else [])
            rows = {key: {} for key in topics}
            def receive(key, packet):
                kind, msg, info = decode(packet.data)
                if kind == 'clock':
                    rows[key][ns(msg.clock)] = info
            subs = [node.create_subscription(String, '/ch13/reuse/ingress/'+key,
                    lambda p, key=key: receive(key, p), 16) for key in topics]
            pub = node.create_publisher(Clock, '/clock', 1)
            def wait(predicate, limit=4.):
                end=time.monotonic()+limit
                while time.monotonic()<end:
                    rclpy.spin_once(node, timeout_sec=.02)
                    if predicate(): return True
                return False
            self.assertTrue(wait(lambda: pub.get_subscription_count()>0 and
                all(node.count_publishers('/ch13/reuse/ingress/'+key)==1 for key in topics)))
            # Discover a stable endpoint set before testing the invariant.
            end=time.monotonic()+.25
            while time.monotonic()<end: rclpy.spin_once(node, timeout_sec=.02)
            self.assertEqual(pub.get_subscription_count(), 1,
                'separate Clock subscriptions independently sample KEEP_LAST(1)')
            for i in range(12):
                stamp=2_000_000_000+i*20_000_000
                m=Clock();set_stamp(m.clock, stamp);pub.publish(m)
                self.assertTrue(wait(lambda: all(stamp in rows[key] for key in topics)))
                infos=[rows[key][stamp] for key in topics]
                self.assertEqual(len({a['publisher_gid'] for a in infos}),1)
                self.assertEqual(len({a['receipt_wall'] for a in infos}),1)
                self.assertEqual(len({a['source_timestamp'] for a in infos}),1)
                self.assertEqual(len({a['relay_gid'] for a in infos}),len(topics))
                self.assertTrue(all(a['source_timestamp']>0 for a in infos))
        finally:
            node.destroy_node();rclpy.shutdown()
            if proc.poll() is None: proc.terminate()
            proc.wait(timeout=5)
    def test_navigation_profile(self):
        self.exercise(False)
    def test_manipulation_profile(self):
        self.exercise(True)

if __name__ == '__main__': unittest.main()
