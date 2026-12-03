# Dataset register (P0-31)

Version 0.1 · Checked 26 November 2026 · Owner: Jesutofunmi · Prepared with Claude

**Status codes:** **A** = approved once a licence is in hand · **C** = conditional, needs a solicitor's answer first · **B** = blocked, owner's terms not yet read · **X** = excluded from the Certivo pipeline.

## 1. The register

| ID | Dataset | Owner's terms (paraphrased) | People depicted agreed? | Status | Decision |
| :--- | :--- | :--- | :--- | :---: | :--- |
| DS-01 | **DeepSpeak** (v1.0, v1.1, v2.0) | Free for research and non-commercial use; the authors say requests for commercial use will be considered. | **Yes** (500 paid participants agreed to inclusion in a dataset for deepfake-detection research) | **A** | Priority 1. Request a commercial licence. Do not download for product use until it is signed. |
| DS-02 | **DFDC** (Meta) | I could not read the terms: the download site asks for an AWS account first. The paper says users must agree to the DFDC terms of service. | **Yes** (paid actors agreed to their likeness being used and manipulated) | **B** | Read the terms (see section 3). If commercial research is allowed, it becomes A. |
| DS-03 | **Deepfake-Eval-2024** | Dataset card says CC BY-SA 4.0 and says that choice is meant to allow commercial use. The paper says users must check the legality of commercial use themselves. Access is gated to people doing deepfake-detection work. | **No** (social-media and platform-user content) | **C** | Evaluation set only, never training. Solicitor to answer the two questions in its data sheet. |
| DS-04 | **FaceForensics++** (and Google's DFD set distributed with it) | Terms of Use allow only non-commercial research and educational purposes; a for-profit employer is also bound. | **No** (source videos from YouTube) | **X** | Do not use. |
| DS-05 | **Celeb-DF v2** | Released under the authors' "Terms to Use Celeb-DF" (not read). The authors say the original videos come from the internet and are not theirs. | **No** (59 celebrities) | **B** (treat as X) | Do not use unless the terms are read and a solicitor says yes. |
| DS-06 | **DeeperForensics-1.0** | Public for non-commercial research purposes; use bound by its Terms of Use. | Source actors **yes** (100 paid actors); the 1,000 target videos come from FaceForensics++, so **no** for those | **X** | Do not use. |
| DS-07 | **FakeAVCeleb** | Request form (updated Sept 2024): non-commercial research and educational use only; a for-profit employer is also bound. | **No** (real videos from YouTube) | **X** | Do not use. |
| DS-08 | **FFHQ** | Dataset under CC BY-NC-SA 4.0 (non-commercial, share-alike). Each image keeps its own Flickr licence. | Not stated | **X** | Do not use. Real still faces only, so little value for us anyway. |
| DS-OWN-01 | **Certivo consented collection** | Our own. See `COLLECTION_PROTOCOL.md`. | **Yes**, by design | Planned | The main training and benchmark source for P0-32 and P0-33. |

## 2. What the register tells us (the D-07 evidence)

- **Almost every public deepfake dataset is research-only.** Of the eight we checked, only two have a realistic route to commercial use (DeepSpeak by licence request, Deepfake-Eval-2024 under CC BY-SA subject to legal review), and DFDC is undecided until we read its terms.
- **Consent is the other half of the problem.** Most of the older sets use videos of real people taken from YouTube without their agreement. DeepSpeak's authors make the same criticism of the field. Even where a licence allows commercial use, holding faces of identifiable people who never agreed raises a UK GDPR question for us `[SOLICITOR]`.
- **So the plan for D-07 is:** license what can be licensed (DeepSpeak, possibly DFDC), keep Deepfake-Eval-2024 as an outside test, and collect our own consented footage for the mid-call benchmark, which no public set provides. See the draft ADR `docs/adr/NEXT-data-sourcing-d07.md`.

## 3. What I could not verify, and what is needed

| Item | What is missing | Who can get it |
| :--- | :--- | :--- |
| DFDC terms | The terms of service sit behind the dfdc.ai download sign-up | Jesutofunmi: open the site, read the terms page, paste the text to Claude |
| Celeb-DF "Terms to Use" | Document not opened | Jesutofunmi or Claude, from the link on the owner's GitHub page |
| Deepfake-Eval-2024 gate text | The Hugging Face access prompt was cut off in what I could see | Jesutofunmi: click through the access form and paste the full agreement text |
| DeepSpeak commercial licence | Price, scope, and whether derived data (splices, re-encodes) and trained models are covered | Request through the owner's licensing form (see the data sheet) |
| Nigerian data-protection duties | Not researched in this step | Solicitor (P0-73) |

## 4. Not yet checked (do not use until they are)

These came to mind as candidates. **I have not read any owner's terms for them**, so nothing is claimed about their licences.

WildDeepfake · ForgeryNet · KoDF · DF40 · DF-TIMIT · DeepSpeak-Agentic (v3, video calls with AI agents; its card says licences for non-academic organisations may be available for a fee) · CelebV-HQ · VoxCeleb · CelebA-Spoof · OULU-NPU · Replay-Attack · SiW

The liveness (presentation-attack) sets matter for the passive-liveness model in P0-34. Check them there.

## 5. Tools that make or process faces (they have licences too)

| Tool | What the owner says (checked 26 Nov 2026) | Consequence |
| :--- | :--- | :--- |
| InsightFace | Code is MIT. Its pretrained models and the training data behind them are for non-commercial research only. The swap models (inswapper) and the recognition model packs need a licence from the owner. | Do not use InsightFace pretrained models or inswapper to create or process product data until licensed. Many open-source swap tools sit on top of them, so check each generator before use. |
| Face detector candidates (for example MediaPipe BlazeFace) | Not read from the owner in this step | Check in P0-34 ("check each licence") |

## 6. Re-check schedule

Re-read every owner's terms at each phase gate, and again before releasing any model trained on a listed dataset.
