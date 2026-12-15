<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:07111f,50:075985,100:06b6d4&height=220&section=header&text=OptiTrack%20AI&fontSize=65&fontColor=ffffff&animation=fadeIn&desc=FSOC%20%7C%20MISSION%20CONTROL%20X&descAlignY=72" alt="OptiTrack AI banner" width="100%" />

[![Typing SVG](https://readme-typing-svg.demolab.com?font=JetBrains+Mono&size=19&duration=3000&pause=1000&color=06B6D4&center=true&vCenter=true&width=650&lines=Intelligent+Optical+Beacon+Tracking;Autonomous+Coarse+Alignment;Predictive+Tracking+%7C+Mission+Control+X)](https://git.io/typing-svg)

**AI-powered virtual camera tracking for mobile Free Space Optical Communication terminals**

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-4.12.0.88-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)
![Three.js](https://img.shields.io/badge/Three.js-000000?style=for-the-badge&logo=threedotjs&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)

![Modules](https://img.shields.io/badge/Functional_modules-8-0891b2)
![Tests](https://img.shields.io/badge/Reported_tests-38%2F38-success)
![Platform](https://img.shields.io/badge/Platform-Windows-blue)
![Scope](https://img.shields.io/badge/Scope-Simulation_only-orange)

[Overview](#mission-overview) · [Architecture](#system-architecture) · [Results](#scientific-benchmark) · [Installation](#quick-start) · [Developer](#developer)

</div>

## Mission overview

OptiTrack AI is a software research prototype for **Development of an AI-Based Virtual Camera Tracking System for Coarse Alignment of Mobile Free Space Optical Communication (FSOC) Terminals**.

Mobile optical terminals require accurate pointing despite motion and environmental disturbances. OptiTrack AI renders a virtual optical beacon, processes camera frames using computer vision and machine learning, predicts target motion, and automatically adjusts a virtual pan-tilt camera. Mission Control X exposes live telemetry, interactive 3D geometry, controls and experiment history.

## Mission Control X

> Screenshot placeholders — capture your actual running dashboard and save the images under `docs/screenshots/` before uncommenting the image links below.

| View | Screenshot filename |
| --- | --- |
| Mission overview and live optical sensor | `docs/screenshots/mission-control.png` |
| Interactive 3D terminal geometry | `docs/screenshots/terminal-3d.png` |
| Environmental disturbance controls | `docs/screenshots/operations.png` |
| Experiment history and charts | `docs/screenshots/experiments.png` |

<!--
![Mission Control](docs/screenshots/mission-control.png)
![3D terminal geometry](docs/screenshots/terminal-3d.png)
![Operations](docs/screenshots/operations.png)
![Experiment history](docs/screenshots/experiments.png)
-->

## System architecture

```mermaid
flowchart TD
    A[Virtual FSOC environment] --> B[Environmental disturbances]
    B --> C[Rendered camera frames]
    C --> D[Adaptive HSV and Random Forest]
    D --> E[Kalman prediction and world bearing]
    E --> F[PID pan-tilt controller]
    F --> A
    D --> G[FastAPI service]
    E --> G
    F --> G
    G -->|WebSocket telemetry and MJPEG| H[React Mission Control X]
    H -->|REST controls| G
    G --> I[(SQLite experiment history)]
    A -. Ground truth for evaluation only .-> J[Benchmark engine]
    F --> J
    J --> K[CSV and JSON results]
    classDef vision fill:#164e63,stroke:#22d3ee,color:#fff;
    classDef control fill:#312e81,stroke:#818cf8,color:#fff;
    class D,E vision;
    class F,G,H control;
```

### Alignment state machine

```mermaid
stateDiagram-v2
    [*] --> SEARCH
    SEARCH --> TRACK: Beacon acquired
    TRACK --> LOCK: Error within tolerance for dwell time
    LOCK --> TRACK: Error exceeds tolerance
    LOCK --> COAST: Measurement lost
    TRACK --> COAST: Measurement lost
    COAST --> TRACK: Beacon reacquired
    COAST --> SEARCH: Prediction timeout
```

## Eight functional modules

| # | Module | Responsibility |
|---|---|---|
| 01 | Virtual camera and FSOC simulation | Target motion, perspective projection and rendered sensor frames |
| 02 | AI optical beacon detection | HSV segmentation, green contrast and Random Forest recognition |
| 03 | Predictive target tracking | Kalman filtering, world-bearing estimation and motion compensation |
| 04 | Automatic coarse alignment | PID control, virtual pan-tilt, lock and autonomous search |
| 05 | Environmental disturbance simulation | Fog, turbulence approximation, vibration, noise, blur and occlusion |
| 06 | Backend and real-time communication | FastAPI, REST, WebSocket telemetry and MJPEG streaming |
| 07 | Mission Control dashboard | React, Three.js, charts, controls and themes |
| 08 | Performance analysis and experiments | SQLite history, ground-truth RMS evaluation and CSV/JSON export |

## Scientific benchmark

The following are the previously reported Phase 9 pilot results: 24 paired trials, three seeds (42, 123, 456), four environments, two methods and 60 frames per trial (1,440 total frames). These are short synthetic experiments, not physical optical link measurements.

| Environment | Detection availability: baseline → optimized | Lock duty: baseline → optimized | Ground-truth RMS: baseline → optimized |
|---|---:|---:|---:|
| Clear | 100% → 100% | 55% → 66.67% | 2.26° → 1.85° |
| Mild | 81.67% → 90% | 23.34% → 50% | 8.64° → 4.66° |
| Moderate | 75% → 75% | 5% → 1.11% | 12.61° → 12.51° |
| Severe | 0% → 0% | 0% → 0% | 62.68° → 62.68° |

**Mild-condition RMS pointing error decreased by approximately 46.1%.** Moderate-condition lock duty regressed, and severe-condition detection failed in both methods.

![Mild RMS reduction](https://img.shields.io/badge/Mild_RMS_reduction-46.1%25-0891b2?style=for-the-badge)

See [pilot benchmark graphs](experiments/phase9_graphs.svg), [CSV](experiments/phase9.csv) and [JSON](experiments/phase9.json). CSV/JSON may reflect newer local runs; the SVG represents the original pilot.

### Reproduce the experiments

```powershell
python benchmark_phase9.py --frames 300 --seeds 42 123 456
```

For a longer evaluation:

```powershell
python benchmark_phase9.py --frames 900 --seeds 42 123 456 789 1024
```

Detection availability measures the presence of a detection, not its correctness. Lock is a simulation-defined coarse alignment state, not proof of an established optical communication link.

## Quick start

### Prerequisites

- Windows, Python 3.11 recommended, Node.js 22 and npm
- Git and a modern browser with WebGL support
- Internet access for initial dependency installation

```powershell
git clone https://github.com/Adhi426/OptiTrack-AI.git
cd OptiTrack-AI
.\Setup-OptiTrack.cmd
.\Launch-OptiTrack.cmd
```

Open **http://127.0.0.1:8000**. The production launcher serves the built frontend through FastAPI. It is a script-based launcher, not a standalone executable.

### Developer mode

Backend terminal (repository root):

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python run_server.py
```

Frontend terminal (repository root):

```powershell
cd frontend
npm install
npm run dev
```

Open **http://127.0.0.1:5173**. Keep both terminals running. Preserve `opencv-contrib-python==4.12.0.88`; avoid installing conflicting OpenCV distributions in the same environment.

### Tests and production build

```powershell
# From repository root, with the virtual environment active
python -m unittest discover -s tests -v
cd frontend
npm run build
```

The last reported local test run passed all 38 Python tests. Re-run tests after changes; the badge is a historical status, not a live CI result.

## API reference

| Interface | Purpose |
|---|---|
| `GET /api/health` | Service health |
| `GET /api/telemetry` | Current telemetry |
| `GET /api/camera.jpg` | Camera snapshot |
| `GET /api/stream` | MJPEG stream |
| `POST /api/control` | Simulation settings |
| `POST /api/aim` | Manual pointing |
| `POST /api/reset` | Reset simulation |
| `GET /api/experiments` | Saved experiments |
| `POST /api/experiments` | Save experiment |
| `WS /ws/telemetry` | Live telemetry |

Interactive API documentation: http://127.0.0.1:8000/docs

## Repository structure

```text
OptiTrack-AI/
├── backend/           # Simulation, vision, tracking, control and API
├── frontend/          # React Mission Control X
├── models/            # Trained Random Forest models
├── experiments/       # Benchmark outputs
├── tests/             # Automated tests
├── docs/              # Technical documentation
├── benchmark_phase9.py
├── run_server.py
├── run_simulation.py
├── Setup-OptiTrack.cmd
├── Launch-OptiTrack.cmd
├── requirements.txt
└── README.md
```

## Limitations and future scope

- Environmental effects are simplified synthetic approximations, not calibrated atmospheric propagation models.
- Synthetic candidate classification does not establish real-world detection accuracy.
- Severe disturbances and moderate-condition lock performance require further investigation.
- Future work: physical camera and gimbal validation, calibrated optical channel modeling, improved reacquisition and longer independent experiments.
- The application is intended for local research use; production authentication and deployment hardening are outside the current scope.

## Developer

**Adhithya Navaneethakrishnan**  
B.Tech Information Technology · V.S.B. Engineering College (Autonomous), Karur  
Graduating batch: 2028 · Interests: AI and software development

[![GitHub](https://img.shields.io/badge/GitHub-Adhi426-181717?style=for-the-badge&logo=github)](https://github.com/Adhi426)

## Acknowledgments

Built as an individual academic research project using Python, OpenCV, FastAPI, React and Three.js. No affiliation with a space agency is implied.

## License

No open-source license is asserted here. Consult the repository's LICENSE file, if present, and applicable institutional requirements before reuse or redistribution.

<div align="center">

**OPTITRACK AI · MISSION CONTROL X · RESEARCH PROTOTYPE**

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:07111f,100:06b6d4&height=100&section=footer" width="100%" alt="Mission Control footer" />

</div>
