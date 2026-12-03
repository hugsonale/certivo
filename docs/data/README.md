# Certivo data governance (step P0-31)

Everything Certivo trains or tests a model on is listed here, with its licence, its consent position and a decision.

| File | What it is |
| :--- | :--- |
| `DATASET_REGISTER.md` | The approved / conditional / excluded list, with licence status and evidence |
| `datasheets/` | One data sheet per dataset (DS-01 to DS-08) plus our own planned collection (DS-OWN-01) |
| `COLLECTION_PROTOCOL.md` | How we collect our own consented data |
| `CONSENT_FORM_DRAFT.md` | Participant information sheet and consent form (DRAFT, needs a solicitor) |

## Rules (from the Master Build Guide, P0-31 and Part 3)

1. **No licence claim from memory.** Every licence statement must come from the owner's own page or terms, with the date it was checked. A third-party summary is a lead, not evidence.
2. **A dataset's terms are re-checked** at every phase gate and before any model trained on it is released.
3. **No scraping of people's faces.** No celebrity or public-figure footage. No footage of anyone under 18.
4. **Data never goes into git.** Only these documents do.
5. **Non-commercial means non-commercial.** If a dataset is research-only, it stays out of Certivo's training, tuning, threshold-setting and any benchmark behind a public claim, unless a solicitor says otherwise in writing or we hold a commercial licence.
6. **No accuracy claim** is made from any dataset until the claims register (Master Build Guide part 11.2) has the evidence.

Status of this pack: **DRAFT v0.1, 26 November 2026.** Nothing here is legal advice. Items marked `[SOLICITOR]` need a qualified lawyer before we rely on them.
