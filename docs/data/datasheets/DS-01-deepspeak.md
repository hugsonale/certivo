# Data sheet: DeepSpeak (v1.0, v1.1, v2.0)

**Status:** A: approved once a commercial licence is signed · **Checked:** 26 November 2026 · **Version:** 0.1

| Field | Entry |
| :--- | :--- |
| Owner and source | UC Berkeley (Farid lab) with a Stanford co-author. Hosted on Hugging Face under `faridlab`. A separate sibling, DeepSpeak-Agentic (v3), is not assessed here. |
| How access works | Request form on Hugging Face. v1.1 carries a custom licence called `deepspeak-v1-1-license`; I have not read it. |
| What it contains | Real webcam recordings from 500 participants overall (220 in v1.x, 280 more in v2), plus fakes made with 14 video engines and 3 voice-cloning engines. About 100 hours in total. Each video is wholly real or wholly fake. Participants read scripts, answered questions and performed head and hand actions. |
| Consent of the people shown | Participants were recruited through Prolific, paid, adults aged 18 to 75, English-speaking US residents. They agreed to their recordings being published in a dataset for deepfake-detection research. The authors say UC Berkeley's human-subjects office classed the collection as exempt. |
| Licence and terms | The paper's abstract says the data is free for research and non-commercial use and that commercial requests will be considered. The Agentic sibling's card says licences are free for qualifying academic institutions and may be offered for a fee to non-academic ones. The licence text for v1.1 and v2 has not been read by us. |
| Intended use at Certivo | Training and evaluating the passive and synthetic-media models (P0-34, P0-35). A model for how to run our own consented collection (see COLLECTION_PROTOCOL.md). Possibly a source of genuine clips for the mid-call benchmark (P0-33) if the licence allows us to splice them. |
| Known limits | English only and US-only participants. Fakes made with open-source tools, not commercial video generators. Fakes are generated offline (one setting simulates live use at about 12 frames per second). The authors say they will not knowingly license it to people building deepfake generators. |
| Open questions | 1. Price and scope of a commercial licence. 2. Does it cover derived material (splices, re-encoded clips, extracted frames)? 3. Does it cover models we train and ship? 4. Can the data sit on our chosen cloud region (D-06)? 5. Can we run a UK or Nigerian participant check against its consent wording? |
| Decision | Apply for a commercial licence now. Do not download for product use before it is signed. |
| Evidence | arXiv 2408.05366 (abstract and appendices); huggingface.co/datasets/faridlab/deepspeak_v2 and deepspeak-agentic (access and licensing notes). |

Rule: terms above are paraphrased from the owner's own pages. Re-read them at every phase gate. Nothing here is legal advice.
