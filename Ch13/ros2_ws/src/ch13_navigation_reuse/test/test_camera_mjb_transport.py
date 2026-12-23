"""Spawn must use an owned private MJB file and retire it after child startup."""
import os,time,hashlib
from pathlib import Path
import mujoco,numpy as np
import pytest
from ch13_navigation_reuse import camera_worker

def probe(path,initial_q,requests,results,ready,stop,latest,dropped,ledger,startup):
    try:
        assert isinstance(path,str),'expected private model path instead of model object'
        p=Path(path)
        assert p.parent.stat().st_mode&0o777==0o700
        assert p.stat().st_mode&0o777==0o600
        m=mujoco.MjModel.from_binary_path(path)
        assert m.nq==len(initial_q)
        startup.send(dict(event='loaded_test',wall=time.monotonic(),cpu=time.process_time(),path=path,sha=hashlib.sha256(p.read_bytes()).hexdigest()))
        startup.send(dict(event='ready',wall=time.monotonic(),cpu=time.process_time()))
        ready.set()
        stop.wait(10)
    except BaseException as exc:
        startup.send(dict(event='error',error=str(exc),wall=time.monotonic(),cpu=time.process_time()))
    finally:startup.close()

def test_spawn_private_mjb_retired_after_ready(monkeypatch):
    m=mujoco.MjModel.from_xml_string('<mujoco><worldbody><body><joint/><geom size=".1" mass="1"/></body></worldbody></mujoco>')
    q=mujoco.MjData(m).qpos
    b=np.empty(mujoco.mj_sizeModel(m),np.uint8);mujoco.mj_saveModel(m,buffer=b)
    monkeypatch.setattr(camera_worker,'render_process',probe)
    w=camera_worker.CameraWorker(m,q,lambda *_:None)
    try:
        row=next(e for e in w.startup_profile['events'] if e['event']=='loaded_test')
        assert row['sha']==hashlib.sha256(b).hexdigest()
        assert not Path(row['path']).exists()
        assert not Path(row['path']).parent.exists()
    finally:assert w.close()
