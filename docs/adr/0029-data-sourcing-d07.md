# ADR 0029: Training and evaluation data sourcing (decision D-07)

- **Date:** 26 November 2026
- **Status:** Proposed (awaiting Jesutofunmi's approval)

## Context
P0-31 needs a data plan before any model training (P0-34 onward). The licence check in `docs/data/DATASET_REGISTER.md` found that most public deepfake datasets are limited to non-commercial research, and most older ones use videos of people who never agreed to their use. No public set provides genuine-then-swap recordings for the mid-call benchmark (P0-33). Certivo is a commercial product, and the Master Build Guide forbids claims we cannot evidence.

## Options considered
1. **Use the public research datasets as they are.** Cheapest. But the licences forbid commercial use, so models and benchmark claims built on them would be exposed. Rejected.
2. **License what can be licensed, evaluate on one outside set, and collect our own consented data.** Slower and costs money, but every dataset has a clear right to be used and we get the mid-call footage we need.
3. **Buy or commission a dataset.** Possible later; no vendor assessed. Not chosen now.

## Decision (proposed)
Option 2:
- Request a commercial licence for DeepSpeak (DS-01). Read DFDC's terms (DS-02) and ask Meta about commercial R&D.
- Use Deepfake-Eval-2024 (DS-03) for evaluation only, after a solicitor answers the share-alike and UK GDPR questions.
- Exclude DS-04 to DS-08 from the Certivo pipeline.
- Build the consented collection (DS-OWN-01) per `COLLECTION_PROTOCOL.md` after its preconditions are met.
- Start from open-source model backbones; check every model's licence in P0-34.

## Consequences
- Easier: every dataset has a recorded right to be used, and claims can be traced.
- Harder: slower start; cost of licences, pay for participants and legal review; our own set will be small, so generalisation to unseen attacks must be tested on outside data.
- Riskier: DeepSpeak's commercial terms are unknown; DFDC and Deepfake-Eval-2024 may turn out unusable.
- Documents to update: claims register (note that no accuracy figure exists yet), P0-52 privacy checklist and the data inventory.

## Related
P0-31, P0-33, P0-34, P0-52, P0-73; D-06, D-07, D-09.
