# Guardian.AI · Engineering roadmap

Original target 31 December 2026 · ₹0 · Local educational demo · Reviewed 2 January 2027

## Current milestone

The [crop prototype](CROP_MODULE_STATUS.md) is available for owner review. Next crop work needs independent agronomist checks on visible features, source disagreements and urgency. Collect distinct farm and plant groups before changing release status. Validate a stronger offline crop identifier separately. Keep the other modules and public deployment on hold. Earlier milestones follow.

[Field results](FIELD_RESULTS.md) · [Original results](ML_RESULTS.md) · [Dataset research](DATASET_RESEARCH.md) · [Training guide](ML_GUIDE.md) · [Status](PROGRESS.md)

The approved offline architecture is in development. The branding milestone is integrated into develop. Keep the interface frozen until the owner explicitly authorizes visual work. Dates below are review checkpoints. Start work when its dependencies are ready.

## Current baseline

- Five modules available. Four scanners check photos only. No approved classifiers, remote providers or risk estimates. English, Hindi and Hinglish retrieval and text-only photo follow-up run locally.
- Verified manifest contract, CPU graph checks, trained reject label, temperature calibration, held-out evaluation, candidate verification and benchmarks. No candidate earns release automatically.
- The original PlantDoc and wildlife probes informed development. Current tests use mixed-source training, a separate quality screen, an optional domain classifier and a new 142-input rejection set. The mixed MobileNetV3Small gate rejects 69 of 72 supported Waykule examples. Rejecting every unrelated input does not justify release at that coverage. Skin and wildlife coverage remain inadequate. Oral research now covers both camera views and a separate image-category pilot.

## Next work · 25–31 December

1. Run [Skin Expanded](notebooks/Guardian_AI_Skin_Expanded.ipynb) once on an eligible free runtime. Check the eight pinned shards, exclusions by class, calibration and patient-held-out coverage. Leave Argentina's HIBA images untouched until an independent clinical protocol is authorized. Broaden darker skin and India coverage only with appropriately reviewed data.
2. Prioritize new field evidence over another identical GPU comparison. Obtain or verify original capture groups, disease labels and reuse rights from the [field leads](DATASET_RESEARCH.md). Verify disjoint training, validation, calibration and independent farm groups with the [new catalogue check](ML_GUIDE.md#planning-disjoint-field-cohorts) and a separate provenance review. Collect confounding controls and paired backgrounds. Predeclare the rejection rules and class targets. Reserve a fresh whole-source test.
3. For Indian reptiles, seek new observers, reviewed lookalikes, unfamiliar species and different regions. Require useful supported recall. For oral categories, review the camp shift, patient linkage and category mapping before another run. Keep all previous scored cohorts in development.
4. Add reviewed multilingual near-misses and emergency phrasings for the [offline assistant](ASSISTANT_RESEARCH.md). Report false answers on unsupported prompts separately from retrieval coverage.
5. Rehearse offline with quality checks and educational guidance. The current evidence does not support scanner activation. No date changes the frontend pause, ₹0 limit, independent lock or main-branch protections.

## Earlier checkpoints · through 20 December

1. Pursue the Sikkim and Maharashtra leads from the [source ledger](DATASET_RESEARCH.md). Resolve rights, review quality, versions, farm and parent-image IDs. Request access only through the appropriate rights holder. Never work around a restriction. Keep unresolved data out of automated downloads.
2. Separate field validation, calibration and a fresh expert-reviewed Indian test by farm, plant, capture session and region. Include different phones, lighting, viewing angles and early versus advanced signs. Document healthy controls and ambiguous labels. Add intact unsupported crops and lookalikes from separate sources. Keep the label set small.
3. Agree on per-class recall, coverage, false acceptance, calibration and latency criteria before one-time evaluation. Keep the 29-image OLID I reserve closed. It can only assess a subset of endpoints. Preserve PlantDoc, Waykule, wildlife and all current negative probes as development evidence.

## Through 24 December · training and assistant quality

- The earlier T4 run with a temporary ZIP64 fix completed selection across three encoders and both FP32 exports. If a future change warrants a new run, check the [pinned notebook](ML_GUIDE.md#field-study-on-google-colab) after reconnecting to Drive. Verify matching checkpoint reuse, FP32 parity and visible CPU reports. Frozen encoders and six MobileNetV3Small tuning epochs have already run locally. Prefer testing new calibration and source shifts to expanding the class inventory.
- For oral research, test genuinely unrelated inputs and broaden the framing study. Disease tasks require de-identified grouped, clinically reviewed endpoints and an independent cohort. For skin, resolve representation, diagnosis verification, device and subgroup coverage before expanding scope. Keep unsupported conditions separate from any interpretation as benign.
- For reptiles, seek larger attributable samples, independent locations, expert-reviewed confusing species and unseen taxa. Never assess venom, handling safety or emergency risk from a prediction.
- Review Hindi, Hinglish and English entries with fluent domain reviewers. Test unsupported requests, emergency escalation, context deletion, mixed languages and phrasing beyond the current word lists. Keep the assistant local with explicit scope limits.

## Through 28 December · integration and verification

- Require licence, data lineage, independent review, uncertainty and domain rejection evidence for each exact model digest. Verify label order and encoder preprocessing, compressed graph parity and per-class behavior. Keep empty registry entries for unapproved domains. Wire approved outputs to the same path online and offline only after review.
- Benchmark cold start, warm median and p95, memory and app overhead on the target laptop. Check large or malformed images, low light, camera failures, offline install, no external requests, session clearing and missing or modified files. Inspect software and model redistribution rights. Archive evaluation evidence privately.

## 29–31 December · demonstration readiness

Rehearse without internet on the laptop using authorized examples. Document limitations, verified capabilities, reproducible test commands and fallback behavior. A photo check plus vetted educational guidance remains the fallback for any unapproved scanner. No scheduled date authorizes frontend redesign, spending, a merge to main or public deployment.

## Field follow-up · 25 December

1. Resolve the Assam acquisition dates, farm and capture identities and duplicate warnings before any evaluation. Keep both releases isolated as a single source. Seek additional reviewed development collections with different cameras and backgrounds. Khagan needs label and grouping checks. TriCrop-Field may add unsupported stresses.
2. Compare field errors by camera and site only when the underlying identities support that comparison. Collect paired framing and background controls on new development data. Hold the operating policy fixed during comparisons.
3. Review the running Skin Expanded experiment from its aggregate counts. Check the case mix at the two oral camps and the snake versus lizard errors before changing rejection or scheduling more training. Expand multilingual follow-up tests with reviewed paraphrases and explicit user intent.

## Active sequence · India-only models

[India model roadmap](INDIA_MODEL_ROADMAP.md) supersedes earlier training suggestions. Tomato file counts are verified. Seek group linkage from Sikkim and controlled-farm metadata from Maharashtra, then confirm distinct natural-scene sites. In parallel seek new reptile observers, audited clinical sites and patient overlap decisions. The next gate is data review. The [offline assistant](ASSISTANT_RESEARCH.md) milestone is complete. Continue with the tomato scanner. Keep Colab training, independent tests and frontend development paused.

## Automation milestone

Four separate India notebooks and an automated development engine are in place. Before a training link can be promoted, confirm the underlying evidence, review and package a development-only source, pin the resulting split and test the source adapter. Verify ICVDD collection locations and find Indian late blight cases from distinct farms. For wildlife, prioritize underrepresented species, sequences and independent expert review. For oral and skin, reconcile historical participant, clinical site and capture overlap before obtaining training files.

## 28 December follow-up

The ICVDD catalogue discrepancy is accounted for in healthy okra. The matched India source probe now needs approved original tomato images from distinct farms with overlapping cameras and verified late blight. Expand wildlife beyond the current contributor pool. Review [DermaCon-IN and CODE](INDIA_DATASET_RESEARCH.md#clinical-sources) permissions and clinical grouping evidence. No owner GPU session is needed.

The [follow-up reptile search](INDIA_DATASET_RESEARCH.md#additional-inaturalist-observations) reached 58 quality-review photographs. Next check pit viper taxonomy and independent contributor sources. Require verified live status before adding any observation from the additional institutional catalogues.

The crop intake now distinguishes published digests from actual verified archives. Resolve legitimate file access and obtain the missing group evidence before proposing a split.

Wildlife QC now covers 64 observations across 26 reported species. Target new contributors for underrepresented pairs. The live recheck of the first 17 did not change the count.

Keep IEEE DataPort subscriber files closed. Verify patient and site linkage across CODE versions and related research. Never nominate the earlier release as an independent cohort.

Both 160 and 224 px are feasible for a [development comparison on the laptop](ML_RESULTS.md#synthetic-cpu-sizing--29-december-2026). Obtain pathology-reviewed tomato photos from distinct farms with plant and session identifiers before fitting either resolution.

The [chatbot development checks](ASSISTANT_RESEARCH.md#development-checks) now cover 588 prompts and additional conversation tests. Keep specialist and fluent-speaker review open. Next work on Indian tomato field evidence and the matched resolution comparison.

The paired comparison is implemented behind the existing dataset review. Obtain natural field evidence for early blight, late blight, healthy and unsupported plants across distinct farms and capture groups. Keep previous field probes and the Rajasthan training-only audit separate.

Exclude repackaged collections and growth stages from the tomato disease evidence. The Sikkim and Maharashtra archives now pass checksums. First recover source-backed farm, plant, capture and parent links plus independent review of the 41 Sikkim target-folder entries. Seek additional natural sites and unrelated controls before fitting.

Start Sikkim source linkage review with the seven temporally close pairs. Retain all other photos for equal scrutiny, including 65 without usable capture tags.

Check for source-confirmed capture locations and anonymous field groups behind Digital Green submissions. Keep search results, enhanced duplicates and unseparated TriCrop photos outside all experiments.

Obtain source evidence before fitting any field model. Once approved, keep stretch as the baseline, investigate full-frame aspect-preserving resize at 224 px, and report coverage, false acceptance and worst-farm recall together. Validate each transform in training, export and offline use before any product change.

Check the per-role overlap of field labels on the same farms before starting a free GPU run. A layout with disjoint but entirely condition-specific sites cannot resolve a farm effect.

Resolve anonymous plant, farm, parent and session evidence with the Rajasthan and Sikkim source owners. Independently verify permitted use, original labels and overlap before considering either for development. Keep Gujarat non-target QC separate.

Before a tomato run, resolve any transformed matches against the source records. Use the camera-screened report for coverage, rejection and accepted accuracy. Keep model-only metrics alongside it to isolate capture losses.

Review loss of usable calibration farms and the effect of repeated plant views before comparing models. Test directional camera movement with independently reviewed real photos before proposing a new focus rule.

The dataset-only comparison is available locally. Keep the [Sikkim demonstration](ML_GUIDE.md#sikkim-examples) reproducible with published material. Further crop work should use public releases with explicit reuse terms. No permission requests or outreach. The general scanner still requires independent field and plant evidence.

## Crop Phase 2 review gate · 2 January 2027

Read [current limitations](CROP_REMAINING_LIMITATIONS.md) and review the two false reassurance cases before further development. Preserve the current samples as examined benchmarks. Next proposed task is a separately sourced, plant-grouped Indian field study with paired views and expert labels for one narrowly defined visual problem. No tuning on the new 56, general release, module switch or training request.
