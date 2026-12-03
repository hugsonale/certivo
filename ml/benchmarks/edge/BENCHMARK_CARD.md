# Benchmark card: Certivo edge benchmark v0 (harness 0.1.0)

**Status:** harness built and tested on generated patterns. No real data yet. No result exists.

## Purpose
Show how an on-device deepfake/liveness model behaves on video that has been through a typical call. One clip gets one verdict (genuine or synthetic). It does **not** measure mid-call swaps (that is P0-33, a separate benchmark) and it is **not** a server benchmark.

## Conditions in v0 (`conditions_v0.json`)

| Group | Conditions |
| :--- | :--- |
| Reference | `clean` (no lossy re-encode; the threshold is chosen here) |
| Codec at 600 kbps | VP8, H.264, VP9 |
| Bitrate | 1500 kbps, 250 kbps at 240 p, and a drop from 1500 to 250 kbps half way |
| Packet loss (H.264, 600 kbps) | 1%, 3%, 5%, 10%, in bursts averaging 3 packets |
| Lighting | dim, bright, noisy (sensor noise) |
| Combined | a good call, and a poor one (VP8, 250 kbps, 240 p, 5% loss, dim) |

Encoders run in real-time, low-latency mode with a key frame every 60 frames. The condition values are **my planning choices**, not taken from ML sections 2.2 and 2.3, which I have not seen. They are conditions, not accuracy targets. No target exists and none is invented.

## Known approximations (be honest about these)

1. **Packet loss is applied to whole encoded frames (container packets), not to network packets.** Lost frames show as freezes and decoding errors. A real call also has retransmission and key-frame requests, which are not modelled. The first frame is never dropped.
2. **A bitrate change starts a new encoded segment**, so the codec restarts with a fresh key frame at the change. Real adaptation is smoother.
3. **"Varied cameras" cannot be simulated.** It comes from the people we record. Camera and device tier are recorded per clip and reported as groups.
4. **Lighting is simulated with filters** before encoding. It approximates, not replaces, recording in real rooms.
5. **Codec choices (VP8, H.264, VP9)** come from general knowledge of what browser calls use, to be confirmed against ML section 2.2.
6. Outputs are bit-identical on the same machine and ffmpeg version. A different ffmpeg build may differ slightly; the version is stored in `benchmark.json`.

## Rules for using it
- Test clips are never used to train, tune or choose a threshold.
- Models are compared only on the same `benchmark_version`.
- With few people the numbers are meaningless; the report warns below 30 test participants.

## Open items
- Reconcile conditions and metric definitions with ML sections 2.2 and 2.3.
- Confirm the score convention matches the score-packet confidence field.
- Fill with real clips after the P0-31 preconditions are met.
