# Viva preparation
1. What is FSOC? Optical data transmission through free space rather than a fiber.
2. Why coarse alignment? It brings terminals into approximate pointing alignment before fine tracking.
3. Why Random Forest? Lightweight candidate classification on CPU; no GPU required.
4. Why HSV? Separates hue and saturation from brightness; green contrast supplements it under fog.
5. Why Kalman? Predicts motion and handles noisy or missing measurements.
6. Why PID? Converts angular error into bounded pan/tilt correction.
7. What is camera-motion compensation? Convert pixel rays into world bearings using camera orientation.
8. What is lock? Measured error within one degree for 0.35 seconds; not proof of a physical link.
9. Why ground truth? Independent evaluation of pointing error, not controller input.
10. Why WebSocket? Continuous telemetry without repeated polling.
11. Why SQLite? Lightweight persistent experiment snapshots.
12. What failed? Severe detection and moderate lock performance; synthetic data and short trials limit generalization.
13. What next? Better acquisition under occlusion, longer trials, calibrated optics and hardware validation.
