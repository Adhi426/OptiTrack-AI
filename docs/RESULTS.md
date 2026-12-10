# Pilot results
24 trials, 60 frames each, seeds 42, 123, 456. Means across seeds. B/O = baseline/optimized.

| Environment | Detection % B/O | Lock % B/O | Truth RMS deg B/O |
|---|---:|---:|---:|
| clear | 100.00/100.00 | 55.00/66.67 | 2.26/1.85 |
| mild | 81.67/90.00 | 23.34/50.00 | 8.64/4.66 |
| moderate | 75.00/75.00 | 5.00/1.11 | 12.61/12.51 |
| severe | 0.00/0.00 | 0.00/0.00 | 62.68/62.68 |

Detection availability is not accuracy. Moderate lock regressed and severe detection failed. Synthetic environments are not calibrated. No physical link was tested. Run longer trials with independent seeds before making broader claims.
