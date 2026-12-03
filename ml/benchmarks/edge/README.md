# Edge evaluation benchmark (step P0-32)

Measures how well an on-device model tells genuine faces from synthetic ones **after the video has been through a call**: re-encoded with a call codec, squeezed by a bitrate change, hit by packet loss, filmed in poor light.

It is kept separate from any server benchmark on purpose (a manifest that says anything but `edge` is refused).

**What is built:** the harness (clip degradation, licence guard, metrics, versioning, report). **What is not here:** any real footage or model. Real clips arrive from the consented collection (P0-31) and models from P0-34 onward. Until then the harness is proven on generated test patterns with no people in them.

## What it reports

Genuine is the positive class. A model's score means "confidence this face is genuine", from 0 to 1. A clip is accepted when its score is at or above the threshold.

| Metric | Meaning |
| :--- | :--- |
| Accuracy | Share of clips judged correctly |
| FAR (false accept rate) | Share of synthetic clips accepted as genuine |
| FRR (false reject rate) | Share of genuine clips rejected |
| AUC | Chance a random genuine clip scores above a random synthetic one (threshold-free) |
| Calibration error | Expected calibration error, 15 equal-width bins |

Balanced accuracy is also given because the two classes may not be equal in size. Every number has a 95% range from resampling whole participants.

## One-time setup (Git Bash on Windows)

1. Install ffmpeg (the video tool the harness drives):
```
winget install Gyan.FFmpeg
```
Close and reopen Git Bash afterwards, then check it with:
```
ffmpeg -version
ffprobe -version
```
2. Install the Python packages:
```
cd ~/desktop/exclusive/certivo/ml/benchmarks/edge
pip install -r requirements.txt
```

## Check everything works on your computer

```
cd ~/desktop/exclusive/certivo/ml/benchmarks/edge
python -m edge_bench selftest
python -m pytest -q
```
`selftest` builds a tiny benchmark from test patterns and scores random guesses. It ends with `SELFTEST PASSED`. **The numbers it prints are random and mean nothing.** The tests take about two minutes.

## Real use (later)

1. Write a manifest (JSON Lines). Line 1: `{"benchmark_kind": "edge", "schema": 1}`. Each other line is one clip with `clip_id`, `path`, `label` (`genuine` or `synthetic`), `split` (`val` or `test`), `participant_id`, `dataset_id`, and optionally `camera` and `device_tier`.
2. Check it (this also runs the licence guard):
```
python -m edge_bench validate path/to/manifest.jsonl
```
3. Build the degraded clips. This writes a versioned folder, `benchmark.json` and `test_hashes.txt`:
```
python -m edge_bench build path/to/manifest.jsonl --out out/bench-v1
```
4. Run your model on every clip in `out/bench-v1/clips/` and write one line per clip and condition: `{"clip_id": "...", "condition_id": "...", "score": 0.93}`.
5. Score it:
```
python -m edge_bench score --benchmark out/bench-v1 --predictions preds.jsonl --model-id my-model --model-version 0.1.0 --out out/report-v1
```
Open `out/report-v1/report.md`.

## Rules the code enforces

- **Licence guard.** A clip from a dataset not allowed in `allowed_datasets.json` stops the build. That file mirrors `docs/data/DATASET_REGISTER.md`; today only our own consented collection and the harness test patterns are allowed.
- **Split by person.** One participant can never be in both `val` and `test`.
- **No peeking.** The threshold is chosen on validation clips only (equal-error point on the `clean` condition), unless you pass a fixed `--threshold`. Test scores never touch it.
- **Nothing skipped silently.** Missing or extra predictions are an error.
- **Versioned.** `benchmark_version` is a hash of the manifest, the conditions file and the harness version. `test_hashes.txt` lists the test clips so we can prove they were never trained on.
- **No claims.** Every report says it is internal. Nothing in it may be quoted without a claims-register entry.

See `BENCHMARK_CARD.md` for the conditions and the known approximations.
