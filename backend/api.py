"""Local-only API. Run with one Uvicorn worker."""
import asyncio, json, sqlite3, time
from contextlib import asynccontextmanager, closing
from pathlib import Path
from typing import Literal
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.responses import StreamingResponse, HTMLResponse, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, ConfigDict
from backend.service import Engine

class Controls(BaseModel):
    model_config=ConfigDict(extra='forbid')
    level: int|None=Field(None,ge=0,le=3)
    robust: bool|None=None
    auto: bool|None=None
    detector: Literal['ml','hsv']|None=None
    hidden: bool|None=None
    distractor: bool|None=None
    paused: bool|None=None
class Save(BaseModel):
    name: str=Field(min_length=1,max_length=100)
class Aim(BaseModel):
    pan: float=Field(ge=-180,le=180)
    tilt: float=Field(ge=-85,le=85)

def create_app(db_path=Path(__file__).resolve().parents[1]/'data'/'experiments.sqlite3'):
    db_path=Path(db_path)
    def connect(): return sqlite3.connect(db_path,timeout=5)
    @asynccontextmanager
    async def lifespan(app):
        db_path.parent.mkdir(parents=True,exist_ok=True)
        with closing(connect()) as db, db:
            db.execute('CREATE TABLE IF NOT EXISTS experiments(id INTEGER PRIMARY KEY, name TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP, telemetry TEXT NOT NULL)')
        app.state.engine=Engine()
        async def loop():
            while True:
                start=time.monotonic(); await asyncio.to_thread(app.state.engine.step)
                await asyncio.sleep(max(0,1/30-(time.monotonic()-start)))
        task=asyncio.create_task(loop()); app.state.task=task
        try: yield
        finally:
            task.cancel()
            try: await task
            except asyncio.CancelledError: pass
    app=FastAPI(title='OptiTrack AI',version='0.8.0',lifespan=lifespan)
    app.add_middleware(CORSMiddleware,allow_origins=['http://localhost:5173','http://127.0.0.1:5173'],allow_methods=['GET','POST'],allow_headers=['Content-Type'])
    def engine(): return app.state.engine
    @app.get('/',response_class=HTMLResponse)
    def home(): return (Path(__file__).parent/'preview.html').read_text(encoding='utf-8')
    @app.get('/api/health')
    def health(): return {'status':'error' if app.state.task.done() else 'ok','version':'0.8.0'}
    @app.get('/api/telemetry')
    def telemetry(): return engine().read()[0]
    @app.post('/api/control')
    def control(body:Controls): return engine().configure(body.model_dump(exclude_none=True))
    @app.post('/api/reset')
    def reset(): engine().reset(); return engine().read()[0]
    @app.post('/api/aim')
    def aim(body:Aim):
        e=engine()
        with e.lock:
            e.configure({'auto':False}); e.camera.pan=body.pan; e.camera.tilt=body.tilt; e.control.reset(); e.telemetry=e.snapshot(None,None,None); return e.telemetry
    @app.get('/api/camera.jpg')
    def camera():
        jpg=engine().read()[1]
        if not jpg: raise HTTPException(503,'Frame not ready')
        return Response(jpg,media_type='image/jpeg',headers={'Cache-Control':'no-store'})
    @app.get('/api/stream')
    async def stream():
        async def frames():
            while True:
                _,jpg=await asyncio.to_thread(engine().read)
                if jpg: yield b'--frame\r\nContent-Type: image/jpeg\r\nContent-Length: '+str(len(jpg)).encode()+b'\r\n\r\n'+jpg+b'\r\n'
                await asyncio.sleep(.067)
        return StreamingResponse(frames(),media_type='multipart/x-mixed-replace; boundary=frame',headers={'Cache-Control':'no-store'})
    @app.websocket('/ws/telemetry')
    async def ws(socket:WebSocket):
        origin=socket.headers.get('origin')
        if origin and origin not in {'http://localhost:8000','http://127.0.0.1:8000','http://localhost:5173','http://127.0.0.1:5173'}:
            await socket.close(code=1008); return
        await socket.accept()
        try:
            while True:
                await socket.send_json((await asyncio.to_thread(engine().read))[0])
                try:
                    msg=await asyncio.wait_for(socket.receive(),timeout=.1)
                    if msg['type']=='websocket.disconnect': break
                except asyncio.TimeoutError: pass
        except WebSocketDisconnect: pass
    @app.post('/api/experiments',status_code=201)
    def save(body:Save):
        data=engine().read()[0]
        with closing(connect()) as db, db:
            cur=db.execute('INSERT INTO experiments(name,telemetry) VALUES (?,?)',(body.name,json.dumps(data))); return {'id':cur.lastrowid,'name':body.name,'telemetry':data}
    @app.get('/api/experiments')
    def history():
        with closing(connect()) as db:
            return [dict(id=i,name=n,created_at=t,telemetry=json.loads(v)) for i,n,t,v in db.execute('SELECT id,name,created_at,telemetry FROM experiments ORDER BY id DESC LIMIT 100')]
    return app
app=create_app()
