# Consented collection protocol (P0-31)

Version 0.1 DRAFT · 26 November 2026 · Owner: Jesutofunmi · Prepared with Claude
Status: **not approved. Nobody is recorded until section 1 is complete.**

## 1. Preconditions (all must be ticked before the first recording)

- [ ] Legal entity that will be the data controller is decided (D-09). The consent form names it.
- [ ] Consent form reviewed by a solicitor, covering UK and Nigerian data-protection law (P0-73). `[SOLICITOR]`
- [ ] A short data-protection impact assessment for the collection is written (starts P0-52). The ICO says biometric data used in a high-risk way can need one even when it is not used to identify people.
- [ ] Storage place decided: encrypted, in a UK or EU region by default (D-06), not on a personal laptop.
- [ ] Retention period decided (see 7.4).
- [ ] Participant pay rates decided, per country.
- [ ] A person other than the recorder can answer participant questions and withdrawal requests (contact email set up).

## 2. Purpose, in one sentence

To create footage of consenting adults so we can train and measure Certivo's edge model on video-call-like conditions and on mid-call identity swaps (P0-32, P0-33, P0-35, P0-39), which no public dataset provides.

**We do not** use this footage to recognise or identify anyone, to build face templates, to make deepfakes for anyone's use, to sell, or to share outside Certivo. (This follows the Vision's rule against holding biometric templates.)

## 3. Who can take part

- Adults only (18 or over). Under-18s are never recorded.
- Not public figures. No celebrity footage, no footage from the internet, no scraping of faces. Ever.
- Taking part is voluntary. Do not recruit people who may feel pressure to say yes (employees, people who owe you a favour). The ICO warns that consent is weak where there is an imbalance of power.
- Aim for a spread of ages, genders, skin tones, devices and lighting, across **both markets (UK and Nigeria)**, because P0-39 needs subgroup and budget-phone results.

**Planning estimates (mine, not from the documents; change them freely):** a pilot of about 10 to 15 people to test the process, then a first collection of about 100 people split between the UK and Nigeria. DeepSpeak's authors used 500, which is a useful reference point, not a target.

## 4. Consent: layered, separate boxes, no bundling

Each is its own tick box (see `CONSENT_FORM_DRAFT.md`):

1. **Required.** I agree to be recorded and for the recordings to be used to build and test Certivo's detection models.
2. **Required to be in the "swap" part, optional for the "genuine only" part.** I agree that my face may be used to make synthetic manipulated versions of my videos or other participants' videos, for detection training and testing only.
3. **Optional.** I agree to give my age range, gender and a self-chosen skin-tone category so Certivo can test fairness. (Ethnic origin is a special category of personal data in UK law, so this is its own optional choice. `[SOLICITOR]` to confirm how skin-tone categories are treated.)
4. **Optional.** Audio. Default is video only (D-08).
5. **Never by default.** Sharing with other researchers or publishing. If we ever want this, it needs a new consent from each person.

**Withdrawal.** A participant can withdraw at any time by email. We delete their recordings, their generated fakes and their contact details from the dataset and from future training. We cannot remove their influence from a model already trained, and the form says so plainly. Dataset and model versions are logged so we can show which versions included them.

## 5. Recording sessions

Each participant records themselves in a web page in their normal call setup (their own laptop or phone, their own room). Nothing is installed. The recorder is our own page, not a third-party call service. Each session lasts about 20 to 30 minutes.

| Session | What the participant does | Used for |
| :--- | :--- | :--- |
| A. Genuine call | Talk to camera about a prompt, read a sentence, turn head, look away, gesture, in normal light | Genuine class (P0-32) |
| B. Everyday disruptions | Leave the frame and return, change the lighting, cover and uncover the camera, pull the connection for a few seconds | False-trigger measurement (P0-33) |
| C. Source clips | Short, well-lit, front-facing clips | Source or target for synthetic swaps (needs consent box 2) |
| D. Live swap (second phase) | While a swap tool runs on their own camera, in a call with a team member | Realistic live-injection recordings (needs consent box 2) |

Spliced mid-call recordings (genuine, then synthetic from a labelled second) are built from A and C by us. Their switch time is stored as a label, never guessed.

## 6. Making synthetic footage

- Only from consenting participants' footage. Never a real celebrity or any non-participant.
- Pairs are chosen by participant-declared attributes and by a person looking, **not by running a face-recognition model that creates face embeddings** of participants. (DeepSpeak used embeddings for pairing; for us that cuts against the no-templates rule.) *Proposal, your call.*
- Each generator tool is licence-checked first (see register section 5). InsightFace's swap models need a licence from the owner.
- All fakes are labelled, kept in the same secure store as the genuine footage, and never leave it.

## 7. Handling the data

1. **Pseudonyms.** Video files carry a random participant code. Names, emails and payment details are stored separately, with a different access list, and linked only by the code.
2. **Storage.** Encrypted at rest and in transit, in the region decided under D-06. Never in git (the `ml/` workspace from P0-30 already forbids this). Never on chat tools, email or personal drives.
3. **Access.** A named list of two people. Access is logged.
4. **Retention. `[DECIDE]`** The period is deliberately not set here, as with score-event retention, until the privacy review (P0-52). The form has a placeholder.
5. **Deletion.** A tested deletion routine for one participant's data, run on withdrawal and at the end of the retention period.
6. **Records kept.** Consent version, time of consent, which boxes were ticked, withdrawal date if any. Per participant.

## 8. Building the dataset

- **Split by person, never by clip.** A participant's footage appears in only one of train, validation and test.
- The benchmark test split is **never used for training or tuning**. Keep a hash list so this can be shown.
- Hold out at least one swap tool for testing only, so the benchmark measures generalisation to a tool the model has not seen.
- Record the demographics, devices and conditions of each split in the data sheet DS-OWN-01 (fairness report, P0-39).

## 9. Problems

- A participant is upset or changes their mind during a session: stop, delete the session, no questions.
- A recording is leaked or sent to the wrong place: this is a user-safety incident first. Tell the affected participants promptly, then follow the incident runbook (P1-23). `[SOLICITOR]` on any legal notification duty.
- A swap looks identifiable as a real person who did not consent: delete it.

## 10. Decisions I need from you

1. The legal entity (D-09).
2. UK and Nigeria pay rates, and how participants are paid.
3. Where footage is stored (D-06).
4. Retention period.
5. Whether you accept the no-face-embeddings rule for pairing (section 6).
