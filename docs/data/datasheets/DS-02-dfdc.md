# Data sheet: DFDC, the Deepfake Detection Challenge dataset

**Status:** B: blocked until the terms are read · **Checked:** 26 November 2026 · **Version:** 0.1

| Field | Entry |
| :--- | :--- |
| Owner and source | Facebook AI (now Meta). Preview set about 5,000 videos, full set about 124,000 per Meta's page (the paper gives 128,154 clips from 3,426 actors). |
| How access works | Through dfdc.ai. Meta's page says you need an AWS account with an IAM user and access keys to download. |
| What it contains | Face-swap videos made by two (preview) or eight (full) manipulation methods, with the original footage. Used in a Kaggle competition. |
| Consent of the people shown | Meta and the paper say the people in the videos were paid actors who agreed to their likeness being used and manipulated to build the dataset. |
| Licence and terms | NOT READ. The terms sit behind the download sign-up. The preview paper says users must agree to the DFDC terms of service. One third-party summary calls it non-commercial, but that is not the owner's wording, so it is a lead only. |
| Intended use at Certivo | If terms allow, a large consented source of face-swap training and test data for P0-34 and P0-35. |
| Known limits | DeepSpeak's authors note that only a small subset of the labels is public today and that the set drew criticism for failed swaps labelled as fakes and inconsistent annotations. The Meta page reports that the top competition models scored far lower on a hidden test set than on the public one, so generalisation is poor. |
| Open questions | 1. What do the terms say about commercial use and about commercial R&D? 2. The actors agreed to Meta's use. Does that agreement cover a third party like us? 3. Is a separate commercial arrangement possible? |
| Decision | Read the terms. Until then, do not download. |
| Evidence | ai.meta.com/datasets/dfdc (fetched 26 Nov 2026); arXiv 1910.08854 and 2006.07397; DeepSpeak paper appendix B. |

Rule: terms above are paraphrased from the owner's own pages. Re-read them at every phase gate. Nothing here is legal advice.
