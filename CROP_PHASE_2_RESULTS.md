# Guardian.AI · Crop Phase 2 results

2 January 2027 · Experimental public-photo scanner · ₹0 · Local preview only

**The main disease recognition target was missed.** On the original 74 photos, the scanner named one pest and no diseases. It flagged fewer healthy references, mostly by withholding judgment. The stronger checks cost time and reduced broad agreement. Keep both versions as development evidence. See [protocol](CROP_PHASE_2_PROTOCOL.md), [comparison](CROP_MODEL_COMPARISON.md), [case ledger](CROP_DISEASE_EVALUATION.csv) and [remaining limitations](CROP_REMAINING_LIMITATIONS.md).

## Evidence and denominators

| Measure | v1 development | Phase 2 same photos | Phase 2 new photos |
|---|---:|---:|---:|
| Real crop photographs | 74 | 74 | 56 |
| Correct crop, all photos | 60/74 (81.1%) | 60/74 (81.1%) | 44/56 (78.6%) |
| Crop name returned | 61/74 | 61/74 | 46/56 |
| Correct among named crops | 60/61 | 60/61 | 44/46 |
| Wrong crop / withheld crop | 1 / 13 | 1 / 13 | 2 / 10 |
| Broad health agreement | 64/74 (86.5%) | 55/74 (74.3%) | 42/56 (75.0%) |
| Healthy label and no obvious damage | 10/20 | 10/20 | 6/14 |
| Healthy incorrectly flagged | 9/20 (45%) | 2/20 (10%) | 1/14 (7.1%) |
| Healthy label, minor / unresolved | 0 / 1 | 2 / 6 | 2 / 5 |
| Affected label and visible concern | 54/54 | 45/54 | 36/42 |
| False reassurance on affected labels | 0/54 | 0/54 | 2/42 (4.8%) |
| Named cause on specific pest or disease cases | 2/24 | 1/24 | 1/18 |
| Wrong supported name on those cases | 0 | 0 | 0 |
| Correct among specific answers given | 2/2 | 1/1 | 1/1 |
| First / top-three matches on specific cases | 2 / unavailable | 1 / 1 | 1 / 1 |
| Offline crop names | 0/74 | 0/74 | 0/56 |
| Mean / median summed API seconds | 4.36 / 4.06 | 11.52 / 11.66 | 12.43 / 11.37 |

On development the 24 comparable labels cover 9 cutworm, 6 host-specific Alternaria, 3 aphid, 3 Cercospora and 3 miner photos. Twenty healthy, 12 broad, 8 nutrient, 3 reddening, 3 genus-only Alternaria, 3 mixed and 1 physiological label are outside this denominator. V1's two hits were leaf miners. Phase 2 retained C052. C054 had contradictory mining evidence and was withheld. No evidence supports reliable disease classification from this result. For the 74, there were 14 health abstentions and 3 minor-mark reports. Agreement among the 57 definitive broad calls was 55/57. Report both the lower coverage and the cases left unresolved.

The 17 original noncrop and invalid challenges were blocked again without uploads. They include unrelated objects and synthetic quality challenges. They do not measure rejection in the general population. No private uploads, unpublished clinical photos, locked studies or quarantined material were used.

## Nine original healthy disagreements

These are interpretations of visible differences and provider records. Without the actual plant and expert reannotation it is impossible to separate model errors, genuine small marks and label noise with certainty. The old rule treated most reported signs as stress. Phase 2 checks focus, tissue, extent and corroboration before making a broad call.

| Case | Plausible source of disagreement | New disposition |
|---|---|---|
| C004 | Natural okra lobes and localized openings on otherwise green tissue | Minor marks |
| C010 | Background colour and faint speckling, characterized as cosmetic on review | Uncertain |
| C013 | Green foreground mixed with mottling and yellow background foliage | Uncertain |
| C014 | Ragged edges versus a small imperfection on a lobed leaf | Uncertain |
| C024 | Tiny marks and shade, previous winding trail could not be resolved | Minor marks |
| C027 | Possible feeding marks and yellowing on a brightly lit castor leaf | Still flagged |
| C029 | Bright castor lobes and apparent openings, second reading cosmetic | Uncertain |
| M01 | Glare and pale streaks along parallel veins | Still flagged |
| M02 | Similar lighting and normal veins, conflicting injury assessment | Uncertain |

The 12 withheld bean identities remain unresolved. No trustworthy pod and supporting plant cues were available. C058 remained a wrong crop, chilli on a tomato reference. Testing the same C052 and C003 again in Chrome produced different readings. A specific answer can disappear on repeat even when the uploaded pixels are unchanged. The registered cohort uses its original captures without choosing more favourable repeats.

## What the test supports

For each image, verify the source and bytes, run local gates, then capture opt-in observations without labels or filenames. The rich prompt allows up to three hypotheses. A second prompt sees the photograph without those answers. The baseline crop reader supplies identity when the first gives substantial uncertainty on a known non-bean host, or the original assessment if the detailed service is unavailable. The application checks host, plant part, supporting features and counterevidence against [reviewed patterns](crop_scan/verification.py). Specific names in inspection instructions do not count as predictions. All scientific and Hindi names come from a local mapping. Zero results were used to fit model weights.

Development used 74 new primary calls, 71 usable, 3 service failures, 71 blind detail requests with 1 failure, and 34 matched cached original checks. The reported duration is the sum of measured provider times per case. The original calls were measured previously. Times exclude user interaction, CLIP, decoding and rendering. The laptop also ran tests during collection.

## Fresh image test

The 56 previously unused evaluation images comprised 34 KhetLeaf, 12 Dapoli tomato and 10 maize. Selection excluded the original 74 and 24 extra framing probes by byte and perceptual similarity. This is an image-disjoint test within known sources. Neither independent farms nor independent plants can be established. The results were read only after the development protocol and decision code were fixed. No decisions were tuned against this sample.

Of 18 specific disease or pest cases, F035 was the one supported name, a leaf miner on tomato. The remaining 17 were withheld. There were no named diseases or supported nutrient deficiencies. The other rows comprise 14 healthy, 8 nutrient, 6 broad, 4 mixed, 4 genus-only and 2 symptom-only labels. No broad label received species-level credit. Top-three review added no correct cases.

**False reassurance occurred twice.** F017 brinjal was labelled aphids and F037 tomato was labelled leaf miner. Both received no obvious damage in the pictured tissue. Even a clear-looking view can miss a pest. F023 healthy castor was flagged for apparent chewing. F004 and F018 were both okra, returned as strawberry and castor respectively. Six Indian flat beans, two long beans and two brinjal images received no crop. Broad agreement was 42/45 on decisive calls. Nine uncertain and two minor-mark reports remain in the all-image denominator.

There were 56 primary calls, 2 service failures and 1 timeout, plus 53 detail calls and 28 conditional baseline requests with 1 service failure. These figures include a real timeout and fallbacks. The single correct identification in 18 cases has a descriptive Wilson 95% interval of about 1.0% to 25.8% under independent sampling. Related plants, class balancing and repeated sources limit that assumption. One correct name cannot support a precision claim.

## Quality checks

- Replayed the preserved responses through the application. Verified all report sections, embedded URLs, case identifier, issue time and model in the extracted PDFs. Compared report answers with saved-context chat and checked fertilizer, action and spread follow-ups. All 130 real-photo reports passed these checks, along with the expected 17 rejections. No quantitative dose pattern was found. The app uses only the reviewed source collection.
- The 20 fixed references include [TNAU cotton](https://agritech.tnau.ac.in/crop_protection/cotton_diseases/cotton_d6.html), [castor](https://agritech.tnau.ac.in/crop_protection/castor_diseases/castor_d2.html), [brinjal](https://agritech.tnau.ac.in/crop_protection/brinjal_diseases_2.html), [okra](https://agritech.tnau.ac.in/crop_protection/bhendi_diseases_4.html), [maize rust](https://agritech.tnau.ac.in/crop_protection/maize_disease_new/maize_4.html), [maize magnesium](https://agritech.tnau.ac.in/agriculture/plant_nutri/maize/maiz_magnesium.html) and [Indian extension referral](https://www.pib.gov.in/FactsheetDetails.aspx?Id=150641&lang=8&reg=20). The magnesium page has an inconsistent browser title but its body describes maize magnesium deficiency. Thirteen links returned HTTP 200 directly. Six Minnesota links returned HTTP 403 to scripted requests and Utah State had a connection error. The published pages were verified separately. No provider-supplied citations enter the report.
- Management text is locally authored and includes no chemical prescription or fertilizer quantity. Automated dose-pattern checks and report agreement cannot establish recommendation accuracy. No independent agronomist adjudicated these cases.
- Browser checks used Chrome at 1366 × 880 and 390 × 844 in mobile emulation. Verified upload, live analysis of the two public examples, matching PDF downloads, report chat in Hinglish, replacement and consent reset, removal of old results on rejection and return home. Two views of a single public tomato photograph (full view and derived crop) were also checked locally without consent. A phone camera and a true multi-angle field set remain untested.
- No paid subscription, hosted deployment, training run, production release, registry entry or additional API key. Current spending ₹0 under the owner-confirmed unbilled project.

## Reproduction and credits

The original [ledger](CROP_EXTERNAL_TEST_RESULTS.csv) and [test report](CROP_REAL_WORLD_TEST_REPORT.md) are unchanged. [KhetLeaf](https://doi.org/10.5281/zenodo.22937994) by Chaudhari and Jani, [Dapoli](https://doi.org/10.17632/rv3kxfv47y.1) by Khan et al. and [maize](https://doi.org/10.17632/34gb2gr7p2.1) by Vishnu Khade are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Public photos were resized and re-encoded for inference. See the per-row credits for the rejection set. Store images, model files, raw measurements, generated PDFs and screenshots outside Git.

With the original authorized sample, reviewed archives, private measurement caches and test dependencies prepared, replay locally with the commands below. Report outputs use exclusive creation to preserve the evidence. Use a separate audit checkout for another run.

```powershell
python -m training.crop_phase2_review development --reports
python -m training.crop_phase2_review fresh --reports
python -m training.crop_phase2_export
```

The capture steps require explicit authorization for the reviewed public sample and a verified free project. [Development capture](training/crop_phase2_capture.py) uses development then detail. [Fresh acquisition](training/crop_phase2_sample.py) uses assemble, local, public-free-gemini, identity and detail. The paired pilot used earlier instructions. Running compare now tests today's schema. New calls are stochastic. Never overwrite the original observations or report another draw as an untouched holdout.

## Verification record

The full 285-test suite passed on Python 3.12.4 and 3.13.13 with zero skips and failures. One additional regression for the unknown versus mixed wording was then covered in the final 23-test crop suite on each version. Dependency checks passed on both test environments and the Streamlit preview. Notebook dependencies were unchanged. The post-browser wording correction was checked by replaying all 91 original rows. Only the evidence, alternative and management fields changed. The original decision and scoring fields were identical.

The original implementation remains at `ef34128`. Structured capture and CPU probes landed in `effa0e5`, decision and test protocol in `00f8e48`, and report clarification and export checks in `e6c5258`. Review this evidence before further crop experiments.
