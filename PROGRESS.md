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

## Automated India workflow · 25 December 2026

- Four [direct Colab links](ML_GUIDE.md#run-all-notebooks-for-the-india-track--25-december-2026) pinned to df559fd. Each returned HTTP 200 and matched the reviewed notebook SHA on GitHub. Running the generated cells locally in the current state stopped before installation, image acquisition or training. No owner GPU action is needed. The clinical path is local-only.
- [ICVDD-5 catalogue](INDIA_DATASET_RESEARCH.md#indian-tomato-observations-and-capture-time-audit) verified, 870 rows and 147 tomato rows with no late blight. The 1,831,054,268-byte v1 archive download was interrupted by DNS failure and resumed at 469,762,048 bytes. At the engineering checkpoint at least 704,643,072 bytes were present. Do not process partial files. Collection sites and plant keys are still unresolved.
- 24 new licensed Indian reptile originals bring the disjoint review sets to 41 observation records, 10 species and 14 states or union territories. Nine additional Indian tomato observations lack condition labels. No new independent training groups approved. The local clinical overlap checker uses metadata only.
- 132 tests passed under Python 3.12.4 and 3.13.13 with no failures or skips. Dependencies passed. Keras and TensorFlow deprecation warnings remain. Verified the four new notebooks, regenerated all 13 without drift and checked historical results, links and private backup. The first catalogue test import and notebook preflight found incomplete generated source and a domain placeholder respectively. Both were fixed before commit. Synthetic FP32 smoke testing succeeded without activating models.
- Git checkpoints 445fe06, df559fd, 62b5b3e and a150110 are pushed. No frontend, assistant, release registry, protected test, legacy notebook, main, develop or backup changes. No paid services. Next verify the original archive and reconcile filenames. Retain strict exclusions even after a successful checksum.

## ICVDD archive completion · 25 December 2026

The pending ICVDD download completed and passed the publisher checksum. A streaming audit found 880 JPEG entries, 875 distinct hashes, 870 unique catalogue matches and ten extra healthy okra filenames. All 147 tomato entries decoded. None has verified farm or plant keys. All report the same phone model. The 27 Septiria versus Septoria spellings remain under review. No India training plan is approved. See [the final file evidence](INDIA_DATASET_RESEARCH.md#icvdd-archive-verified--25-december-2026). Next seek verified site records and Indian late blight examples, then repeat admission checks before any training.

Final checks passed on Python 3.12.4 and 3.13.13 with 134 tests each, zero failures, zero skips and clean dependency checks. A first comparison had treated spaces and underscores differently between the folder and catalogue. After normalizing both sides, all 870 filenames were checked again. The 27 spelling discrepancies remain. The focused inventory and archive tests passed again on both versions.

## India source verification · 28 December 2026

- Pushed a3d9c89 for targeted Indian wildlife searches and clinical linkage, 405bfe6 for the training-only source comparison and fbb9b91 for separate IBP image-rights checks. See the [source review](INDIA_DATASET_RESEARCH.md#india-source-review--28-december-2026) and [machine-readable decisions](training/india_inventory.json). All 34 entries remain outside approved training and independent evaluation.
- Verified the [Rajasthan archive](INDIA_DATASET_RESEARCH.md#rajasthan-field-benchmark) under noncommercial research terms. Of 1,244 distinct training files, eight have only late blight annotated and none has an early blight or healthy box. Split membership was checked without opening evaluation images or labels. The first audit expected a leakage report absent from the actual release. It now directly cross-checks the included assignment, training files and two annotation formats. The documented command passed live.
- Verified eight more licensed reptile originals for a total of 49 across 16 species. The India Biodiversity Portal metadata search returned 385 records, zero documented photo licences. No clinical files acquired. DermaCon-IN and CODE need access review and linkage evidence. No real model run or independent access.
- The source-probe fixture initially varied brightness without sufficient contrast. The IBP audit initially confused an omitted geographical flag with an explicit issue. Fixed the fixture and separated missing from adverse evidence. Full discovery passed 143 tests on Python 3.12.4 and 149 on 3.13.13. The two audits were added or extended during the runs. The final 14 focused tests passed on each version, including all new audit cases. No final failures or skips. Both dependency checks passed. All 13 notebook files passed schema checks and remain unchanged.
- Next prioritize independent field sites with plant, capture and diagnosis evidence for every target. Seek additional reptile contributors and review lookalikes. Frontend and chatbot unchanged. No GPU request, spend or deployment.

## Reptile intake follow-up · 28 December 2026

- Pushed a198689 for the Rajasthan and India source inventory. A follow-up search added nine licensed originals across five additional species. All 58 saved QC images passed repeat contributor, byte and fingerprint checks. Taxonomy and individual sequence review are pending. No new training group or test assignment.
- GBIF did not recognize the requested order rank for Squamata. Matched the accepted class key with two species and checked the lineage and species key on every new candidate. Of 1,264 rows, 291 passed metadata checks and 282 shared contributors. The [other seven catalogues](INDIA_DATASET_RESEARCH.md#additional-occurrence-catalogues) yielded 17 Zenodo manifest matches. No media fetched from those catalogues.
- The 15 focused wildlife and inventory tests and the full 56-test India suite passed on Python 3.12 and 3.13 with zero failures or skips. No shared notebook or application dependencies changed. Seek verified farm-level tomato evidence and additional independent reptile observers. No clinical access, classifier release or GPU session.

## Crop publisher verification · 29 December 2026

Matched the Sikkim v3 and Dapoli v1 listings and SHA-256 declarations. Both direct downloads returned 403. Zero image bytes acquired. Full-text requests for two field papers also returned 403. Reviewed their abstracts and the mixed D59India listing. The [catalogue recheck](INDIA_DATASET_RESEARCH.md#indian-tomato-catalogue-recheck--29-december-2026) records the limits. Fixed stale wildlife and inventory summary counts. No new class, approved group or training run.

Pushed 1f6d3d1 for the crop publisher audit. Both catalogue and inventory suites passed on Python 3.12 and 3.13 after normalizing a spelled-out count in the summary. The [training box audit](FIELD_RESULTS.md#rajasthan-annotation-scale--29-december-2026) ran on the verified archive. Three synthetic tests passed on both versions. Compare 160 and 224 px only after eligible field groups exist.

## Reptile follow-up · 29 December 2026

Pushed cfaf630 for the training geometry diagnostic. Verified six more Indian wildlife originals and the [aggregate coverage](INDIA_DATASET_RESEARCH.md#wildlife-contributor-review--29-december-2026). All eight private QC sets matched the inventory. The initial 17 originals were also rechecked online without retaining the originals and matched their historical aggregate. Total 64 across 26 species names, 16 states or union territories. Of 785 new rows, 97 met metadata checks and 91 shared contributor identifiers. Sixteen focused source, snapshot and inventory tests passed on each Python version. No new independent groups or training jobs.

## Clinical metadata and field source checks · 29 December 2026

Pushed e4d4601 for expanded wildlife coverage. The [clinical audit](training/india_clinical_audit.py) now checks dHash consistency across tasks with identical pixels and sends near copies attributed to different patients for local review, even in one role. Only synthetic linkage data was used. The public CODE metadata comparison confirmed four shared package declarations across releases. The first live run used the response instead of its headers for content type. Corrected and tested actual JSON handling and rejection of a binary response. Both clinical suites passed on Python 3.12 and 3.13. No clinical images were opened or sent. The [new field lead](INDIA_DATASET_RESEARCH.md#sangali-and-satara) requires subscription access and remains closed. Full discovery passed 175 tests with no failures or skips in each supported runtime before the separate synthetic timing study. Dependency checks passed.

## India export regression · 29 December 2026

Pushed 34ea663 for the clinical conflict checks. During a local synthetic timing trial the strict CPU runtime accepted both MobileNetV3Small sizes and rejected the first EfficientNetB0 graph. Inspecting the 160 px export showed a valid RGB input and two unused Keras normalization captures. Reused the field pipeline's checked finalizer before hashing and parity checks in the India runner. Regenerated all notebooks in order. Only the four India books changed. They embed the single graph check without the historical evaluation entry points. All four still stop at source eligibility. No authorized jobs, training data, protected outcomes or clinical transfers.

## Offline benchmark and notebook verification · 29 December 2026

Pushed fc2a5fe for the India exporter and verified all four notebook files byte for byte on GitHub before updating the [Colab links](ML_GUIDE.md#run-all-notebooks-for-the-india-track--25-december-2026). A local comparison of historical notebooks initially flagged Windows line endings. With CRLF normalized, all nine matched the original Git content. All 13 passed schema checks and cell compilation. The full suite including the [benchmark](training/india_size_bench.py) passed 181 tests on Python 3.12.4 and 181 on 3.13.13. Zero failures and skips. Both dependency checks passed.

The [complete repeat on the AMD A4-7210](ML_RESULTS.md#synthetic-cpu-sizing--29-december-2026) measured 800 warm calls with synthetic inputs and no task training. At 224 px, two-thread median times were 81.52 ms for MobileNetV3Small and 177.56 ms for EfficientNetB0. Both are feasible research options. No model qualifies for integration. Next seek naturally photographed tomatoes with farm, plant, session and diagnostic evidence, and new observers for the underrepresented Indian reptile pairs. No Colab action, clinical transfer, frontend change or expenditure.

## Guardian Chatbot · 29 December 2026

Resumed from 6cc3f4c with the owner's authorization. Reproduced routine oral advice for breathing difficulty and a missed misspelled cobra bite. Added a separate multilingual escalation layer. Nineteen focused tests passed on each supported Python version. No interface or classifier changes.

Pushed 712880b for emergency handling. Added 14 lessons across the four topics and a bounded local spelling index. The [588 prompts](tests/chat_cases.txt) initially had 69 mismatches. Fixed a missed emergency phrase, prevention and unsupported prompts, then two remaining Hinglish cases. The 26 focused tests passed on both Python versions, including a session with a crop follow-up and reset. [Local measurements](ASSISTANT_RESEARCH.md#development-checks) cover 2,940 warm replies per runtime. No new dependency for the app, classifier activation, deployment or UI edit.

Pushed 60ca385 for the offline lessons, source retrieval and 588 development prompts. Full discovery on Python 3.12 caught a stale expectation in test_hinglish that was absent from the earlier focused set. A user reporting tooth pain now receives dental referral guidance. Kept the original symptom and translation checks, explicitly asserted dentist and emergency escalation text, and added an ordinary dental hygiene prompt for the general answer. All 33 focused tests, including five initial crop-pair cases, passed on both Python versions.

## Tomato scanner follow-up · 29 December 2026

Pushed faa8ef3 for the dental regression correction. The [paired study](training/india_crop_pair.py) now runs a closed preflight. The live command returned no approved farm and plant cohort and created no work directory. The [catalogue follow-up](INDIA_DATASET_RESEARCH.md#tomato-field-catalogue-follow-up--29-december-2026) screened metadata for 266 DataCite results and 75 Crossref results. OpenAlex rate-limited a second search. No new eligible photos or independent groups. No real model training or evaluation.

Six synthetic tests covered matched settings, distinct resolutions, eligibility, missing denominators, farm pairing, quality failures, validation membership, input integrity and a mocked 12-fit workflow. After the earlier dental test failure, final discovery passed 197 tests on Python 3.12.4 and 197 on 3.13.13, zero failures or skips. Both dependency checks passed. The 13 notebooks, frontend and classifier runtime were unchanged. Next verify accessible Indian field originals for both blights, reviewed healthy and unsupported controls with farm, plant, session and parent links. No owner GPU action needed.

## Tomato provenance checks · 29 December 2026

After 3ff29be, verified the full TNAU metadata and a bounded Dindigul prefix. Found extensive historical catalogue overlap. Reviewed the GITAM and Rajasthan mirror rights. Added four held entries to the [inventory](training/india_inventory.json). No downloadable training cohort from these listings.

Pushed 2550a07 after correcting a partial-page fixture and passing all 15 catalogue, inventory and publisher tests on both runtimes. The paired comparison now reports plant and farm sensitivity and checks capture consistency before fitting. Eight paired tests passed on Python 3.12 and 3.13. A real preflight stopped without fitting because no reviewed crop cohort is available.

## Two tomato archives verified · 29 December 2026

Pushed 2c15a84 for farm sensitivity. [The Sikkim and Dapoli audit](INDIA_DATASET_RESEARCH.md#verified-indian-tomato-archives--29-december-2026) verified 682,237,248 bytes from the original CC BY 4.0 endpoints after the previous HTTP 403 responses. Windows tar reported unsupported LZMA. Used an isolated py7zr reader and streamed the verified 7z archive in memory. The resumable fetcher rechecked both live listings and existing files. No dataset, private identifiers, image manifests or model binaries committed.

The Python 3.12 source summaries and repeat under 3.13 agree. 82 Sikkim and 106 Dapoli tomato files decoded. Ten Dapoli files form four possible near-duplicate families. No duplicate families across collections. Zero verified independent plants. The next data requirement is expert review and farm, plant, session and parent evidence for the 41 Sikkim target-folder files plus additional independent Indian fields. No eligible fit, test access or app release.

Full discovery passed 211 tests on Python 3.12.4 and 211 on 3.13.13 with zero failures or skips. Both dependency checks passed. The Sikkim publisher explicitly disclaims verified plant-level independent partitions. The private archives remain ignored by Git.

Pushed b960432 for private archive acquisition and QC. On both Python versions the [Sikkim timing screen](INDIA_DATASET_RESEARCH.md#sikkim-capture-timing-review) found seven pairs within 30 seconds, including four across condition folders. The private worksheet passed local checks for 82 unique keys, seven reciprocal links and empty evidence fields. No upload, external contact, training or partitioning.

After adding three capture-review tests, full discovery passed 214 tests each on Python 3.12.4 and 3.13.13. No failures or skips. Both dependency checks passed. Verified the four aggregate timing rows against the local archive. The related author search located no separate released farm groups.

## Tomato evidence · 30 December 2026

Continued from a2c4e42. Verified Digital Green's release card and annotation table and three exact archive directory ranges without requesting photographs. Added three held sources to the inventory. [Source results](INDIA_DATASET_RESEARCH.md#farmer-submissions-and-archive-reuse--30-december-2026) leave the crop preflight closed. No new eligible farm groups or independent data.

Pushed 48e5f00 for the registration and reuse audit. The five new catalogue tests and six inventory tests passed on both Python versions. The [framing audit](FIELD_RESULTS.md#tomato-framing-and-farm-sampling--30-december-2026) and 1,000 synthetic plant-selection trials agreed across Python versions. Updated sampling and capture consistency checks for all future crop arms. Added matched-coverage replay in the standalone paired comparison. No threshold was lowered.

Regenerated the original notebook first, then the field notebooks and India notebooks. Verified that the nine historical notebooks are unchanged and each India notebook differs only in the shared tomato selection cell. All four ran the no-install preflight in both test environments. The release registry, India jobs and plan pins are still empty.

Pushed 8d90871 for farm sampling, framing and matched coverage. The first full run exposed a stale test expectation when the new session consistency check caught a contradictory farm assignment earlier. Separated that case from a valid two-farm fixture where holding out related farms removes an entire class. All 228 tests then passed on Python 3.12.4 and 3.13.13. Fetched the pushed branch and verified all four notebook blobs against the immutable GitHub raw files byte for byte before updating the guide. All historical pins are unchanged.

[All three Sikkim versions](INDIA_DATASET_RESEARCH.md#sikkim-version-identity-and-annotation-evidence--30-december-2026) share a single archive. Ran the new evidence check against the existing private worksheet on both Python versions. Results agreed, all 82 records are pending and the worksheet hash stayed unchanged. The separate field study mentions two localities but supplies no verified file mapping. The next task is obtaining source-linked anonymous capture and pathology records and distinct eligible development farms. No source contact was sent. No GPU action is needed.

Final checks for this change passed 233 tests on each of Python 3.12.4 and 3.13.13 with zero failures and skips. Both dependency checks passed. Restored the guide heading used in five links and verified all 325 local references in 16 Markdown files. Verified the four current India notebook sources, nine historical notebooks, and the disabled crop preflight. No new model scores. The app, independent evaluation and frontend remain unchanged.

## Tomato field splits · 30 December 2026

Continued from a68b71c. Reproduced a split problem on sparse synthetic sites. A random 128-trial search and matched arm checks succeeded in 25 of 96 layouts. The [new allocation and overlap checks](FIELD_RESULTS.md#sparse-tomato-farm-partitions--30-december-2026) handled all 96 while exposing label isolation at every site. The proposal cannot authorize training. Both Python environments passed the crop partition and notebook tests. Regenerated all three notebook sets in order. Only the two embedded study modules in each India notebook changed.

## Field evidence and offline integration · 31 December 2026

Pushed 8e862be and verified all four India notebook blobs against the fetched revision and GitHub raw files. The nine original notebooks stayed unchanged. [Synthetic integration](ML_RESULTS.md#synthetic-indian-tomato-integration-check--31-december-2026) passed using both cached encoders, both resolutions and 32 FP32 comparisons on eight generated validation images. No real disease training.

Expanded the inventory from 54 to 56 entries. [KhetLeaf](INDIA_DATASET_RESEARCH.md#khetleaf-v10) contributed 2,023 non-target training photos for private QC, including 101 brinjal photos. No new eligible field groups. An interrupted ZIP directory request succeeded on a smaller range. The shared downloader now retries an incomplete HTTP chunk without appending unverified bytes. The first retry fixture modelled the wrong response attribute. Corrected it and reran both Python versions. The separate local Sikkim worksheet remains unchanged. No researcher contact, patient data transfer, public deployment or release.

Final regression passed 244 tests on Python 3.12.4 and 244 on Python 3.13.13 with zero failures or skips. Both dependency checks passed. Verified 338 local links, 13 notebooks and the empty release configuration. The offline integration test ran separately on 3.12. The next step needs written source evidence for rights, disjoint plant and farm identities, reference labels and capture history. No Colab run is ready. The frontend, main branch and independent lock stayed unchanged. Expenditure was ₹0.

## Tomato development safeguards · 1 January 2027

Reproduced four missing rejection checks with synthetic images. The corrected [verifier](training/india_policy.py) now stops transformed copies crossing partitions or conflicting with source identities. A [local comparison](FIELD_RESULTS.md#tomato-photo-overlap-and-camera-checks--1-january-2027) flagged five possible pairs in 2,023 publisher training images from Gujarat. Zero of 82 Sikkim tomato images were flagged. The Sikkim worksheet still has zero complete records. No reviewed independent groups.

Corrected the [validation report](ML_RESULTS.md#tomato-validation-checks--1-january-2027) and tested the all-retake plot. Regenerated notebooks in baseline, field and India order. The four India notebooks still stop at readiness checks. The nine historical notebooks are unchanged. No live classifier, new field training or protected evaluation.

Pushed 405676f to codex/field-reliability. Both dependency checks passed. Python 3.12.4 and 3.13.13 each passed 251 tests with no failures or skips. Verified the four India notebook files byte for byte on GitHub and checked 280 Python cells across 13 notebooks. Updated the readiness links.

The [ledger](training/india_inventory.json) now has 60 entries. Two Assam papers have identical counts in seven classes, with no verified right to the full photo collections. The new IARI lead lacks a separate verified release. The Tamil Nadu export carries conflicting terms. No new training data, no external contact, no change to the frontend or main, ₹0 spent. Next seek documented permission and anonymous plant, farm, session, parent and pathology evidence from Rajasthan and Sikkim. Reconcile source records before requesting GPU time.

## Crop calibration and focus · 1 January 2027

The India research runner now checks camera eligibility before calibration, tests plant burst sensitivity and plots scored validation reliability. [Synthetic calibration](ML_RESULTS.md#calibration-sensitivity--1-january-2027) and [82-photo quality checks](FIELD_RESULTS.md#sikkim-camera-stress-check--1-january-2027) revealed limitations of repeated frames and directional smear. No fitting on study photos, classifier release or independent evaluation. Rebuilt the four India notebooks and validated 280 Python cells across all 13 notebooks.

## Offline Sikkim example mode · 1 January 2027

Pushed e06d578 and verified four notebook pins against GitHub. Switched the immediate crop task to the owner's requested public dataset only. Rechecked the public record and 170,561,971-byte archive. No requests sent. Prepared 82 originals, a 188,960-byte feature file and verified comparison index locally. No external inference or downloaded substitute labels.

The [comparison](ML_RESULTS.md#sikkim-tomato-comparison--1-january-2027) agreed with 48 of 82 published labels. Tested exact membership, 82 modified copies, reference labels and all 82 query exclusions offline. Corrected a sample-selector type mismatch in the Streamlit test and verified both an agreement and a mismatch after changing photos. The user-facing change is limited to functional access and scope text. Medical, wildlife and chatbot functionality, the app design and all release permissions are unchanged.

Final regression passed 263 tests on Python 3.12.4 and 263 on 3.13.13 with no skips or failures. Both dependency checks passed. Verified 364 local Markdown references and the updated GitHub notebook files. Both runtimes reproduced all 82 comparisons. A browser smoke test opened the local crop scanner, selected Dataset examples and checked Photo 01. Project expenditure remains ₹0. Keep this bounded demonstration separate from evaluation of new leaf photos.

## New-photo crop prototype · 2 January 2027

Verified all remote branches. Continued from fde1721 on codex/crop-functional-v1. Tested ONNX CLIP and Gemini 3.1 Flash-Lite on 74 public Indian crop photographs with 17 rejection controls. Correct crop 60, wrong 1, withheld 13. Two possible leaf miner matches. The visual condition comparison flagged nine source-healthy images. No claim of independent disease accuracy.

[Verification](CROP_MODULE_STATUS.md) covers the isolated preview, both Python suites, report and chat checks, desktop and mobile browser emulation. The owner confirmed the free project. No credentials, photos, binary weights or logs committed. Stop after crop review.

## 2 January 2027 · Crop Phase 2 review

Completed the structured provider, evidence checks, knowledge references and uncertainty handling. [Results](CROP_PHASE_2_RESULTS.md) cover the original 74 plus 17 challenges, 56 fresh photos, the paired Gemini pilot, offline probes and live desktop and emulated mobile checks. Crop matching was 60/74 and 44/56. Named matches were 1/24 and 1/18. Two new affected cases received no obvious damage. Zero offline crop names. Both Python versions passed 285 regression tests and the final 23 crop tests. No skipped or failing tests. No new training, deployment or model activation. ₹0. Await owner review.
