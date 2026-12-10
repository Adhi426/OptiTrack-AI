"""Local production dashboard launcher; Ctrl+C stops the server."""
from pathlib import Path
import os, threading, time, urllib.request, webbrowser
import uvicorn
from fastapi.staticfiles import StaticFiles
from backend.api import create_app
ROOT=Path(__file__).resolve().parent

def main():
    os.chdir(ROOT)
    dist=ROOT/'frontend'/'dist'
    if not (dist/'index.html').is_file():
        raise SystemExit('Build frontend first: cd frontend && npm run build')
    app=create_app()
    # Preserve the diagnostic preview under /diagnostic, serve React at /.
    for route in app.routes:
        if getattr(route,'path',None)=='/':
            app.router.routes.remove(route)
            app.add_api_route('/diagnostic',route.endpoint,response_class=route.response_class)
            break
    app.mount('/',StaticFiles(directory=dist,html=True),name='dashboard')
    server=uvicorn.Server(uvicorn.Config(app,host='127.0.0.1',port=8000))
    def open_when_ready():
        for _ in range(100):
            if server.started:
                webbrowser.open('http://127.0.0.1:8000/'); return
            if server.should_exit: return
            time.sleep(.1)
    threading.Thread(target=open_when_ready,daemon=True).start()
    server.run()
if __name__=='__main__': main()
