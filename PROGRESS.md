# Progress · 25 December 2026

## Original audit

Local and GitHub main matched f3ab8d0. The backup/original-f3ab8d0 and develop branches start there. [Technical audit](TECHNICAL_AUDIT.md) records the original environment and independent tensor checks. No original model is suitable for release.

## Branding and UI · feature/branding-and-ui

The feature branch builds on codex/initial-audit to retain the continuity documents. The original local Main.py with previously unpublished changes was copied and hash checked under .local/ before editing. That private copy and the Streamlit secrets file stay outside Git. The historical Main.py is also available in the original Git snapshot.

Implemented an original mark, animated landing and five cards. Preserved Streamlit, upload, camera selection and local follow-up. Replaced the active cloud and unsupported model routes with image property checks and keyword-based assistance. The original model and label assets remain unchanged. Classification is unavailable in all four workspaces. Nothing merged to main or publicly deployed.

Tests cover local assets, SVG namespaces, corrupt files, exposure, navigation, synthetic uploads for all four scanners, camera selection, context handoff and chat reset. Initial return-navigation failures were corrected by registering the component within the current Streamlit runtime. Chrome inspection covered 1310 × 717 and 390 × 844 layouts, intro, skip, cards, dialog, scanner and assistant. Corrected mobile sidebar placement, format wrapping, icon rendering and active-button contrast.

## Development integration and offline research · codex/offline-ml

Verified the branding branch before fast-forwarding develop to 9923c76. Pushed develop and created the isolated research branch. Main and backup/original-f3ab8d0 remain at f3ab8d0. No visual changes after integration. Main.py passes the previous assistant message for local follow-up. No styles, assets or pages changed.

- Closed model registry and portable input, output, calibration and rejection contracts for all four domains. CPU graph execution, evaluation and benchmarking live separately from Streamlit. All unvalidated app calls return unavailable.
- [Dataset inventory](DATASET_RESEARCH.md) covers source rights, grouping and observed counts. [Standalone notebook](notebooks/Guardian_AI_Crop.ipynb) and laptop programs support training, recovery and export. The three-backbone compact comparison selected MobileNetV3Small. The expanded crop baseline scored 907/942 on controlled inputs and 20/48 on the PlantDoc probe before rejection. The score rule accepted 81/96 unrelated wildlife photos. The extra similarity gate rejected those 96, but accepted just 1/36 supported PlantDoc examples. Field performance prevents release.
- Completed research runs for two Indian lizard species, two PAD-UFES-20 labels plus other and SMART-OM camera views. No oral disease detector was trained. No licensed benchmark or clinical photo was added to Git. Verified the temporary health directories were removed and only aggregate study reports retained. See [actual results](ML_RESULTS.md).
- Added bounded English/Hindi retrieval with source references, prior-topic follow-up, photo summaries, unsupported responses and priority snakebite escalation. Content still needs independent expert and translation review.

### Verification

The offline-ml baseline suite passed 33 tests, with zero skips. It covers real CPU graph execution, input and label contracts, file tampering, calibration, rejection, split leakage, interrupted optimizer recovery, generated notebook correspondence, clinical data handling, wildlife rights, conversation context and scanner navigation. Local research dependencies passed pip check. Verified all five retained crop and wildlife research exports. A changed test partition is rejected.

Earlier runs exposed missing local dependencies, a Python path leak in the notebook preflight, incomplete wildlife observer coverage and a source photo outside the pixel limit. Added isolated dependencies, cleaned subprocess paths, pooled eligible wildlife negatives and counted excluded oversized images. Reran affected checks. TensorFlow emitted upstream deprecation messages and a warning about using default pretrained weights at 160 px. Real Colab GPU/reconnect behavior, physical camera capture, a clean offline installation, independent expert validation and full-app memory remain unverified.

## Field reliability · codex/field-reliability

This branch continues b6e6d31. The application interface, original notebook, original models, private backup, empty release registry, main and develop are preserved. External AI remains disabled.

- Checked source rights and expanded [dataset research](DATASET_RESEARCH.md). Reconstructing 1,098 development examples reproduced the cohort hash. Held 29 relatedness-screened OLID I photos separately without scoring. The negative suite includes 118 credited photos and 24 deliberately degraded probes. PlantDoc and wildlife photos that influenced development remain development data.
- Compared three frozen encoders and ran six real MobileNetV3Small progressive epochs locally. Benchmarked confidence, coverage, gate rejection and per-class errors. The new gate rejects too many valid photos. See [results](FIELD_RESULTS.md). No release decision.
- Rechecked a clean download of 96 licensed Indian observations, put one gecko species outside training and measured 2/11 false accepts and 10/14 false rejects. The exercise establishes no safety information.
- Added [four reproducible notebooks](ML_GUIDE.md), embedded dependencies and closed-by-default independent testing. Validated their format, parsed executable cells and ran report plots against local measurements. The public oral and skin pilots reproduce earlier benchmarks. No new disease study. At that point, hosted Colab GPU and Drive recovery were untested.
- Added offline multilingual privacy, capability, contextual follow-up and bite routing tests. Storage questions no longer imply deletion. The assistant does not determine which animal caused an unspecified bite.

### Verification and remaining work

The full suite passed 56 tests with no failures or skips. The local dependency check passed. Both the cached-image and normalization input guards have regression coverage. The first EfficientNetB0 ONNX export failed the single-input check. Two disconnected normalization constants remained declared as graph inputs. The export step now removes only unused captures with the expected names, types and shapes. It rejects connected or unrecognized inputs. A fresh export passed numerical checks and completed CPU evaluation. EfficientNetB0 led frozen validation, but produced 14 correct field answers among 40 accepted versus MobileNetV3Small's 14 among 29. Median latency on two CPU threads was 83.63 versus 26.37 ms. Keep the smaller model as reference. The original baseline remains unchanged.

The earlier [field notebook](https://github.com/vsicsishansinghbhadoria106-a11y/Guardian.AI/blob/4b0de5e0333453009aa9bb4f51780238c0c2759f/notebooks/Guardian_AI_Crop_Field.ipynb) includes this fix. GitHub and local blob hashes matched.

The wildlife job initially deferred because of memory pressure. Running after the crop job completed resolved it. A local comparison command with an unresolved folder argument was corrected and rerun using a separate output. Some Mendeley records were readable, but file access returned HTTP 403. No restricted source was used. No paid service, public deployment or main merge.

Next, pursue a permitted new field calibration and validation source with plant and farm groups. Keep independent test data separate. Follow the [roadmap](ROADMAP.md).

## Notebook repairs · 18 December 2026

- Verified a T4 session using the earlier notebook and a temporary ZIP64 workaround. It finished three-encoder selection, exported control and mixed FP32 candidates and reached the final locked message. The maximum absolute differences from Keras were below 0.000006 on 12 examples per export. No model was registered. No independent predictions were made.
- Fixed absolute ZIP64 seeks and missing process output in the [pinned revision](https://github.com/vsicsishansinghbhadoria106-a11y/Guardian.AI/blob/29bed33b09c63de5af6bf4f7a303685b4261b884/notebooks/Guardian_AI_Crop_Field.ipynb). The archive and output regression tests failed before their respective fixes. All five cached indexes and 143 selected SLIF members passed local checks. The pinned GitHub notebook matched the tested local Git blob.
- All 59 tests passed without skips. Dependency and notebook format checks passed. Keras and TensorFlow emitted deprecation warnings. The repaired benchmark cell captured both thread counts locally using an existing research export. Keep successful runs. A fresh hosted run of the repaired revision and real Drive reconnect remain unverified. See the [recovery instructions](ML_GUIDE.md#if-a-field-cell-stops).

## All five modules · 25 December 2026

- Recorded the six owner-provided T4 validation scores in [FIELD_RESULTS.md](FIELD_RESULTS.md). The saved Drive mixed evaluation matched the field confusion matrices, accepted counts and unrelated rejection. A full local copy of the T4 run directories and both graphs was unavailable for the [read-only hash audit](training/t4_audit.py). No repeat T4 run.
- Used only former training groups for the matched crop comparison. None of the three arms qualified on field validation. The mixed arm missed all healthy probes and accepted 45/142 unrelated inputs. Reviewed larger field leads and added a [farm catalogue check](ML_GUIDE.md#planning-disjoint-field-cohorts). It passed a synthetic CLI test. A fresh reviewed farm cohort with both blights is still missing. OLID I remains closed.
- Completed the local 128-photo Indian species study, including the wolf snake versus krait pair and two unseen species. The FP32 candidate abstained on all 34 test images. Its small memory footprint cannot offset zero coverage. The acquisition check now handles the provider's DETECTED status alongside PRESENT and still verifies media rights and bytes.
- Ran the separate oral image category study. Camp W yielded just two accepted answers from 37 supported images. Preserved the camera-view study. Prepared 1,104 new PAD patient groups across eight shards and an external HIBA metadata check. Only HIBA metadata was audited. No HIBA photographs were downloaded or scored. [Measured results](ML_RESULTS.md) and [data provenance](DATASET_RESEARCH.md) document the limitations.
- Added four [offline educational lessons](ASSISTANT_RESEARCH.md). Reproduced false bite alarms on ordinary English follow-ups and missed Hindi and Hinglish bite reports. Regression tests passed after correcting the routing. All four scanner releases and external providers remain disabled. No frontend changes.
- Published and byte-checked [four standalone notebook files](ML_GUIDE.md#additional-standalone-studies--25-december-2026) at `1abc681b4b919e0aada1e32ee62dfcc1572e1029`. Both generators use a shared visible output bridge. The original crop training recipe is unchanged. Classic ZIP and absolute ZIP64 reads, child failures, embedded code, group boundaries and recovery have regression coverage.

### Verification

- Local Python 3.12.4 and isolated 3.13.13 each passed the initial 76-test suite with no skips, followed by the four new farm tests and 13 assistant tests on each version. The final full Python 3.13.13 run passed 81 tests with no skips. Both dependency checks passed. Keras and TensorFlow emitted deprecation warnings. All nine notebook formats and embedded code passed Python 3.13 checks.
- Ran the extracted Skin Expanded fitting cell on 40 synthetic frames with Python 3.13, real cached MobileNetV3Small weights and CPU inference. Calibration, FP32 export, parity, output reuse and temporary file cleanup passed. The 160 px study uses the 224 px pretrained weights as expected. Tested the eight-shard reader separately with synthetic images and checked the remote shard pins and patient metadata. Real training on the expanded cohort, hosted GPU setup and Drive reconnection remain untested.
- GitHub main already contained a separate Colab save at `6a59c8d` with zero stored outputs. Local main and the original backup remain at `f3ab8d0`. The development branch carries the research changes. No protected branch, application layout or release registry was changed.
- Next fit is Skin Expanded under the [private runtime instructions](ML_GUIDE.md#additional-standalone-studies--25-december-2026). Keep all previous research runs. Before another crop experiment, verify fresh field group provenance and label review. No deadline changes the release criteria.

## Follow-up work during Skin Expanded · 25 December 2026

- The owner's Colab study uses the unchanged pinned Skin Expanded revision. All notebooks, the frontend, application release registry and independent evaluation switches remain untouched. No new skin scores were supplied at the time of this update.
- [Assam](DATASET_RESEARCH.md#real-world-sources--25-december-follow-up) has credible real-world tomato examples with class and location overlap across two published releases. Kept the entire collection quarantined. Confirmed 1,129 matching metadata rows and masks and a 533-row date discrepancy. No evaluation or tuning on this site. The licence and full archive digests passed. Mendeley returned 403 on three file inventories. Those sources remain unadmitted.
- [Paired negative-source study](FIELD_RESULTS.md) used 314 images per arm and cached CPU features. The diverse arm after scaling reduced unrelated acceptance from 60/142 to 3/142 while increasing valid field rejections from 55/72 to 65/72. It lost five correct field answers. In the separate source diagnostic, six border color statistics alone distinguished 133/144 controlled versus Waykule images. Neither result supports release.
- [Clinical and species reviewer](ML_RESULTS.md#what-rejection-removed--25-december-2026) detected 25 correct oral and ten correct species answers withheld by the current decision rules. It checks skin labels and totals using only aggregate data. Expert review and independent validation are still pending. The assistant now follows explicit English, Hindi and Hinglish requests for the last recognized answer. See [assistant tests](ASSISTANT_RESEARCH.md).
- Reproduced missing language switches and unrelated agronomy answers before fixing them. A synthetic color stripe initially crossed the border in the equal-area test. Corrected the fixture and reran the test. A table check hit a rounding tie at 81.25%. Reported both digits and verified all six proportions against the saved counts.
- Confirmed the whole-file publisher checksum and SHA-256. Of 1,129 Assam images, one exceeded the size limit. The 1,128 screened photos had no exact or perceptual matches to 5,206 previous development references under the current rules. Six Assam photos were flagged as possibly related internally. There are no model outcomes for the site.
- Final Python 3.13.13 suite passed 102 tests with no failures or skips. All 84 packages passed the isolated dependency check. Focused Python 3.12 checks also passed. TensorFlow and Keras emitted deprecation warnings. The four notebook pins, 12 project documents, local links, private backup, held-out lock and reported comparison tables were checked.
- Next, review aggregate Skin Expanded output when available. Verify the date and capture definitions for Assam and obtain a separate development site with reliable plant groups. No new GPU trial or threshold change is justified yet.

## India-only core model phase · 25 December 2026

- Continued from 15f6580 on codex/field-reliability. New code requires a reviewed plan, Indian locations and rights, original file and decoded image integrity, disjoint groups, protected labels and per-domain model identity. No plan pins, release entries or independent outcome access.
- [Source research](INDIA_DATASET_RESEARCH.md) records 21 candidate or excluded entries. No tomato farm cohort qualifies yet. Sikkim and Maharashtra archive inventory access remains blocked. Both Assam releases stayed quarantined. The [tomato comparison](training/india_crop.py) produces deterministic matched cohorts on synthetic fixtures.
- Rechecked 17 original wildlife JPEGs in memory across eight states and four species. All 17 live records and media rights matched. Retained only private QC renditions and attribution. Zero independent animal groups certified. No clinical images downloaded. SMART-OM has 229 shared participant codes and 22 identical selections across studies before image filtering. No five-output Skin Expanded aggregate was found.
- Python 3.12.4 and 3.13.13 suites passed, 118 tests each, no failures or skips. Rechecked modified wildlife and inventory tests in both environments. Dependency checks passed. TensorFlow and Keras emitted deprecation warnings. A corrupted-file test initially raised an image decoder error. Moved SHA-256 verification before decoding and reran successfully. Checked nine notebook schemas and code cells, four pinned GitHub blobs, local results and the private backup. No shared notebook dependencies changed.
- Pushed 6a3f087 (intake), 054f104 (cohort and validation diagnostics), 6945cb6 (tomato comparison) and 1047372 (original-file integrity and inventory). No new classifier training, benchmark claims, clinical upload, application changes, merge, deployment or cost.
- Next obtain the Sikkim tomato-only manifest with plant, farm, session, parent and reviewer evidence, then locate distinct natural-scene sites. [Roadmap](INDIA_MODEL_ROADMAP.md) and [proposed gates](MODEL_ACCEPTANCE_CRITERIA.md) explain why no new Colab run is justified.
