# ADR 0030: Edge benchmark design choices (step P0-32)

- **Date:** 3 December 2026
- **Status:** Proposed (awaiting Jesutofunmi's approval)

## Context
P0-32 needs a versioned benchmark with accuracy, FAR, FRR, AUC and calibration error, using call-like degradation. ML sections 2.2 and 2.3 were not available to me, and no real footage may be used until the P0-31 preconditions are met.

## Options considered
1. Wait for real data and the ML text before building anything. Safe, but blocks P0-34 and P0-35.
2. Build the harness now with explicit, changeable conditions, and prove it on generated patterns. Chosen.

## Decision (proposed)
- Genuine is the positive class; score means confidence the face is genuine; accept at score >= threshold.
- The threshold comes from validation clips (equal-error point, `clean` condition) unless fixed by hand. Test data never influences it.
- Loss and bitrate changes are approximated at encoded-frame level (see the benchmark card). Good enough to compare models; not a network emulator.
- A licence guard in code blocks datasets not allowed in the P0-31 register.
- Intervals come from resampling participants, not clips.

## Consequences
- Easier: P0-33, P0-34 and P0-35 can reuse the harness and the same report.
- Harder: conditions may need changing once ML 2.2 and 2.3 are read, which creates a new benchmark version.
- Riskier: approximations could flatter or punish a model in ways a real network would not.

## Related
P0-31, P0-32, P0-33, P0-34; decision D-07; docs/data/DATASET_REGISTER.md.
