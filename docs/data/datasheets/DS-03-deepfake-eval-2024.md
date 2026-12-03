# Data sheet: Deepfake-Eval-2024

**Status:** C: conditional, evaluation only · **Checked:** 26 November 2026 · **Version:** 0.1

| Field | Entry |
| :--- | :--- |
| Owner and source | TrueMedia.org with the University of Washington, Miraflow AI, Georgetown, Chung-Ang and Yonsei universities. Hosted on Hugging Face. |
| How access works | Gated. The authors admit people who are verifiably at research institutions or doing deepfake-detection work, who accept a terms-of-use agreement and give an organisation email plus evidence. They plan to keep the gate until May 2027, then open it to anyone who accepts the terms. |
| What it contains | About 45 hours of video, 56.5 hours of audio and 1,975 images of deepfakes that circulated in 2024, from social media and from users of the TrueMedia.org detection tool. 88 websites, 52 languages. |
| Consent of the people shown | None from the people shown. TrueMedia users were told that what they shared would not be private. |
| Licence and terms | Dataset card: CC BY-SA 4.0, and the authors say this was chosen so commercial use is possible. The paper adds that users are responsible for checking commercial use is lawful. The access prompt also contains a restriction on use that was cut off in what I could see, and using it to train generative models is stated to be out of scope. |
| Intended use at Certivo | An outside, in-the-wild test set for P0-32. Keep it out of training so it stays a clean test. |
| Known limits | Built for evaluation. Mostly not live-call video. Includes images and audio, which are outside our Phase 0 scope (D-08). |
| Open questions | 1. Does CC BY-SA share-alike reach a model we train on it, or a benchmark report built on it? [SOLICITOR] 2. What is our UK GDPR lawful basis for holding images of identifiable people who never agreed? [SOLICITOR] 3. What does the full access prompt say? |
| Decision | Evaluation only. Request access once the solicitor has answered questions 1 and 2. |
| Evidence | Hugging Face dataset card for nuriachandra/Deepfake-Eval-2024; arXiv 2503.02857 (appendix A.5), fetched 26 Nov 2026. |

Rule: terms above are paraphrased from the owner's own pages. Re-read them at every phase gate. Nothing here is legal advice.
