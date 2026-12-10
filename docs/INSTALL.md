# Installation and demonstration
Windows: install Python 3.11 and Node.js 22, then extract the project. Preserve existing .venv, data and .git directories. Stop any existing servers on port 8000. Double-click Setup-OptiTrack.cmd (internet required), then Launch-OptiTrack.cmd. The production dashboard opens at http://127.0.0.1:8000; Ctrl+C stops it. Rebuild after frontend changes. No executable or bundled runtime is supplied.

Development: activate .venv, run python run_server.py; in a second terminal cd frontend, npm install, npm run dev. Open http://127.0.0.1:5173. Swagger: http://127.0.0.1:8000/docs.

Verification: python -m unittest discover -s tests -v; cd frontend and npm run build. Demonstrate clear tracking, mild disturbances, beacon loss and reacquisition, manual aim, experiment save and history. Severe conditions may fail. Do not present coarse readiness as a physical optical link.
