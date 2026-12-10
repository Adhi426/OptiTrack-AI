import tempfile,time,unittest
from pathlib import Path
from fastapi.testclient import TestClient
from backend.api import create_app
class ApiTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/'test.db'; self.client=TestClient(create_app(self.path)); self.client.__enter__(); self.addCleanup(self.client.__exit__,None,None,None)
    def test_health(self): self.assertEqual(self.client.get('/api/health').json()['status'],'ok')
    def test_controls(self):
        self.assertEqual(self.client.post('/api/control',json={'level':2,'paused':True}).json()['settings']['level'],2)
        self.assertEqual(self.client.post('/api/control',json={'level':4}).status_code,422)
    def test_camera(self):
        for _ in range(100):
            r=self.client.get('/api/camera.jpg')
            if r.status_code==200: break
            time.sleep(.02)
        self.assertTrue(r.content.startswith(b'\xff\xd8'))
    def test_websocket(self):
        with self.client.websocket_connect('/ws/telemetry') as ws: self.assertIn('state',ws.receive_json())
    def test_history(self):
        r=self.client.post('/api/experiments',json={'name':'test'}); self.assertEqual(r.status_code,201)
        self.assertEqual(self.client.get('/api/experiments').json()[0]['name'],'test')
    def test_pause_reset(self):
        self.client.post('/api/control',json={'paused':True}); a=self.client.get('/api/telemetry').json()['simulation_s']; time.sleep(.1)
        self.assertEqual(a,self.client.get('/api/telemetry').json()['simulation_s']); self.assertEqual(self.client.post('/api/reset').json()['frames'],0)
    def test_aim(self):
        r=self.client.post('/api/aim',json={'pan':20,'tilt':10}).json(); self.assertFalse(r['settings']['auto']); self.assertEqual(r['pan_deg'],20)
    def test_scene_telemetry(self):
        for _ in range(100):
            data=self.client.get('/api/telemetry').json()
            if 'target_position' in data: break
            time.sleep(.02)
        self.assertEqual(len(data['target_position']),3)
        self.assertIsInstance(data['actual_pan_deg'],(int,float))
        self.assertIsInstance(data['actual_tilt_deg'],(int,float))
