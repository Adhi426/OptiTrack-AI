# OptiTrack AI | FSOC Mission Control

AI-based virtual camera tracking and coarse alignment of mobile free-space optical communication terminals. Software-only research prototype.

**Quick start (Windows):** Run `Setup-OptiTrack.cmd` once, then `Launch-OptiTrack.cmd`. See [installation](docs/INSTALL.md), [architecture](docs/ARCHITECTURE.md), [pilot results](docs/RESULTS.md).

| Environment | Detection % B/O | Lock % B/O | Truth RMS deg B/O |
|---|---:|---:|---:|
| clear | 100.00/100.00 | 55.00/66.67 | 2.26/1.85 |
| mild | 81.67/90.00 | 23.34/50.00 | 8.64/4.66 |
| moderate | 75.00/75.00 | 5.00/1.11 | 12.61/12.51 |
| severe | 0.00/0.00 | 0.00/0.00 | 62.68/62.68 |

## Development history
# OptiTrack AI
Phase 2: synthetic perspective camera and manual pan/tilt. Run `python run_simulation.py`. No AI detection or optical link model yet.

## Phase 3
Run `python run_simulation.py`. WASD aims, R resets, Space pauses, M toggles the binary segmentation mask, Q exits. Detector consumes raw BGR frames only. Ground truth is used only for evaluation. Shape score is heuristic, not calibrated confidence. Angular errors are camera-relative, not direct world-axis gimbal commands. This baseline assumes a green beacon and does not yet include learned AI or automatic tracking. Run `python -m unittest discover -s tests -v`.

## Phase 4
Run `python train_beacon.py` to regenerate the bundled random forest and evaluate on a separate synthetic seed. Run `python run_simulation.py` and `python -m unittest discover -s tests -v`.
T switches ML/HSV, B toggles green distractor, H hides/shows target. Existing controls remain. Cyan trail is filtered position; yellow arrow predicts 200 ms ahead. Prediction expires after 0.6 seconds without measurements. Manual camera changes reset the pixel-space filter. The model classifies HSV candidates, not arbitrary objects; synthetic candidate accuracy is not real-world detection accuracy. No automatic pointing yet.

## Phase 5
Auto alignment starts enabled. C toggles auto/manual; WASD switches to manual. R resets orientation and metrics; T changes detector and resets metrics. H hides beacon, B adds distractor, M shows mask. World-bearing Kalman tracking compensates for camera rotation. PID rates are limited to 65 degrees/s. Lock requires measured error <=1 degree for 0.35 s; readiness is simulated only. Search uses a bounded raster at elevations 0,+/-30,+/-60 degrees. RMS is measured angular error on detected frames only, not ground-truth accuracy. Lock duty includes search time. Run `python -m unittest discover -s tests -v`. Windows GUI not tested in build environment.

## Phase 6
Run `python run_simulation.py`. Keys 0/1/2/3 select clear/mild/moderate/severe combined disturbances. G toggles innovation gating and higher measurement variance (active only outside clear). Changing level or gating resets tracking metrics. Space pauses target and disturbance time, not the controller. Vibration is unobserved by the controller; nominal orientation is used for bearing conversion. Existing controls remain available.

Run `python benchmark.py --frames 300 --seed 42` for eight paired runs and CSV in experiments/robustness.csv. The included phase6_sample.csv is a shorter 120-frame run. Truth RMS includes every frame, including search and occlusion; detection percentage counts any detection, not verified correct detections. Lock is measurement-based, not verified optical link. Timing is machine dependent. Gating can reject genuine observations and does not guarantee improvement. Severe conditions can prevent all detections. Disturbances are phenomenological, not calibrated atmospheric physics. No new dependencies. Run `python -m unittest discover -s tests -v` (26 tests).

## Phase 7: local API
Install `python -m pip install -r requirements.txt`, then `python run_server.py`.
Open http://127.0.0.1:8000 for the browser preview or /docs for Swagger.
Use one worker, loopback only. No authentication; do not expose to a network.
GET /api/health, /api/telemetry, /api/camera.jpg, /api/stream, /api/experiments.
POST /api/control (partial settings: level 0–3, robust, auto, detector ml/hsv, hidden, distractor, paused), /api/reset, /api/aim (pan, tilt), /api/experiments (name).
WS /ws/telemetry sends latest snapshot approximately 10 Hz. MJPEG approximately 15 Hz; both share a single producer. Simulation uses fixed 1/30 s steps, not guaranteed real-time throughput. Frame pan/tilt are pre-command; pan/tilt are post-command. Streams are independently sampled, not synchronized on the client.
Changing level, robust, detector or auto resets the run; hide/restore and distractor preserve tracking state. Pause freezes simulation. Reset preserves settings. Experiment history stores named summary snapshots, not full time series, in data/experiments.sqlite3. GET history returns latest 100. Desktop simulation and benchmark remain unchanged.
Phase 6 limitations remain: severe detection failure and robust gating can reduce lock duty; simplified atmospheric effects; no physical optical link. Browser preview is a diagnostic UI, not Phase 8 dashboard.

## Phase 8 — React mission control
From the project root activate `.venv`, install `python -m pip install -r requirements.txt`, then run `python run_server.py`. In a second terminal run `cd frontend`, `npm install`, `npm run dev`. Open http://127.0.0.1:5173. Node 22 recommended. For a production bundle run `npm run build` and `npm run preview` (backend must remain running). Vite proxies REST, MJPEG and WebSocket to port 8000. The 3D target is simulator truth for visualization only; it never enters the controller. The archive stores snapshots, not full time series. Severe disturbance and gating limitations from Phase 6 remain. The frontend dependency installation/build could not be verified in the offline authoring environment.

## Phase 9
The web backend now uses the augmented forest, adaptive green/HSV proposals, original forest and bright-core heuristic fallback, and revised PID gains. Robust mode uses preset-dependent measurement variance and a wider gate. The desktop application and original benchmark retain legacy behavior. Retrain with `python -c "from backend.vision.optimized import train; train()"`. Run `python benchmark_phase9.py --frames 300 --seeds 42 123 456` from the root. CSV and JSON are saved under experiments. Included results use 60 frames per condition (short pilot, not a steady-state study). Detection availability is not accuracy; false positives and real optical link performance are not established. The synthetic training and evaluation share rendering assumptions. Gains are heuristic, not a formal optimality proof. The backend UI remains Phase 8. 
