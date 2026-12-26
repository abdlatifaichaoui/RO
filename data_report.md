# Data exploration

## PEMS03
- 26208 time steps (5 min each, about 91 days), 358 sensors, 1 feature(s)
- Invalid values repaired (NaN or out of range): 0
- Zero-flow readings: 0.67% (never used as tasks)

| Feature | Min | Median | 95th pct | Max |
|---|---|---|---|---|
| flow | 0 | 136 | 446 | 1.85e+03 |

Average flow per step, by position in the day: lowest 33 (step 36), highest 291 (step 188).

## PEMS04
- 16992 time steps (5 min each, about 59 days), 307 sensors, 3 feature(s)
- Invalid values repaired (NaN or out of range): 0
- Zero-flow readings: 1.59% (never used as tasks)

| Feature | Min | Median | 95th pct | Max |
|---|---|---|---|---|
| flow | 0 | 180 | 508 | 919 |
| occupancy | 0 | 0.0443 | 0.127 | 0.772 |
| speed | 3 | 65.6 | 70 | 85.2 |

Average flow per step, by position in the day: lowest 40 (step 36), highest 334 (step 177).

## PEMS07
- 28224 time steps (5 min each, about 98 days), 883 sensors, 1 feature(s)
- Invalid values repaired (NaN or out of range): 0
- Zero-flow readings: 0.45% (never used as tasks)

| Feature | Min | Median | 95th pct | Max |
|---|---|---|---|---|
| flow | 0 | 304 | 620 | 1.5e+03 |

Average flow per step, by position in the day: lowest 73 (step 37), highest 433 (step 188).

## PEMS08
- 17856 time steps (5 min each, about 62 days), 170 sensors, 3 feature(s)
- Invalid values repaired (NaN or out of range): 0
- Zero-flow readings: 0.35% (never used as tasks)

| Feature | Min | Median | 95th pct | Max |
|---|---|---|---|---|
| flow | 0 | 215 | 497 | 1.15e+03 |
| occupancy | 0 | 0.0601 | 0.136 | 0.895 |
| speed | 3 | 64.9 | 69.6 | 82.3 |

Average flow per step, by position in the day: lowest 68 (step 36), highest 333 (step 207).
