# Architecture
```mermaid
flowchart TD
 A[Virtual target and camera] --> B[Disturbance rendering]
 B --> C[Image-based beacon detection]
 C --> D[World bearing and Kalman tracking]
 D --> E[PID and search controller]
 E --> A
 A --> F[Evaluation only: ground truth]
 D --> G[FastAPI telemetry]
 F --> G
 G --> H[React charts and Three.js]
 B --> H
 H -->|REST controls| G
 G --> I[SQLite snapshots]
```
Eight modules: virtual environment, AI detection, predictive tracking, coarse alignment, disturbances, backend communication, mission dashboard, performance and experiment management. Ground truth is for evaluation and visualization only. The backend is local-only and single-worker. The production launcher serves the built React assets on the same origin as the API. No authentication is implemented.
