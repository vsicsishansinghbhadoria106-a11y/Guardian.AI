# Guardian.AI India model roadmap

Effective 25 December 2026 · ₹0 · Offline CPU · [Source evidence](INDIA_DATASET_RESEARCH.md) · [Proposed evaluation requirements](MODEL_ACCEPTANCE_CRITERIA.md)

## Where we stand

| Priority | Current India stage | Next evidence required |
|---|---|---|
| 1 Tomato | Source archives verified, cohort pending | 82 Sikkim field and 106 Dapoli controlled files checked. Need linked farm and plant keys, pathology review, independent natural-scene locations and matched controls |
| 2 Reptiles | Dataset identified, partial file checks | Complete licensed originals, expert taxonomy and many more contributors per species including lookalikes |
| 3 Skin | Dataset identified, access pending | Verify DermaCon-IN access, consent, ethics, label version, patient and clinic links |
| 4 Oral conditions | Dataset identified, historical pilot only | Verify CODE reuse rights, anonymized cross-study group keys and dental review. Keep camera views separate |

No track has passed full dataset verification, preparation, training readiness, training, evaluation, independent validation, expert review or integration. Previous pilots remain reproducible development evidence only. The demonstration deadline cannot override an evidence requirement.

## Admission procedure

1. Screen a source in the [inventory](training/india_inventory.json). Confirm actual collection, state and original source for every frame, independent of publisher affiliation. Record rights for research, derivatives, redistribution and future commercial use separately. No commercial deployment. Require written scope for restricted material. Clinical use also needs a corresponding consent and ethics assessment. Keep files temporary, local and aggregate-only. No Drive or external clinical transfer.
2. Have a custodian compare original hashes, decoded pixel digests, near matches, original capture families and global group pseudonyms across all releases, prior benchmarks and proposed cohorts. A matched old holdout cannot become independent. Include newly reviewed evidence for geography, permission, labelling, source history and exclusions. The hashes bind the reviewed records. They do not certify truth. Use keyed pseudonyms from a common custodian, never plain hashes of patient or contributor names.
3. Partition by whole groups into train, validation, calibration and locked. Separate farm, plant, session and parent for crops. Separate observer, creator, observation and sequence for wildlife. Separate patient, visit, clinical site and sequence across clinical studies. Keep every derivative inside its original development group. Country is fixed to IN. This track reserves separate collections and states for independent evaluation. Do not put outcome labels or image paths in the locked inventory.
4. Approve only a reviewed, immutable plan fingerprint through a separate code review. The approval mapping is currently empty. Audit each private plan with `python -m training.india_policy PLAN.json --development PRIVATE_ORIGINALS`. Originals are stored by lowercase SHA-256 without extension. Metadata-only review omits the last option. The tool fails closed without a pin. No training is launched. Use synthetic tests in [test_india_policy.py](tests/test_india_policy.py) to understand the schema. Their temporary pins cannot authorize data.
5. Run the tomato design check with `python -m training.india_crop PLAN.json PRIVATE_ORIGINALS`. The private manifest fixes source setting, labelling and all four roles. The tool returns aggregate counts and hashes. The private function that creates the three arms returns training file hashes only. Neither tool provides an independent test reader.

## Next justified experiment

**Question.** With the same number of plants, encoder, optimization budget and unknown examples, does field imagery improve valid field recall and coverage without accepting more unsupported inputs?

- Require two or more distinct natural-scene farms per validation and calibration class just to construct the comparison. This is a structural minimum. Review diversity, power and farm balance before training. Demand enough same-region and same-device controlled and field captures to separate source from condition. A paper-only state versus a field-only state would confound the study.
- Use one representative per connected training plant or near-copy family. Equal even counts per supported class in each arm. Compare all controlled, all field and half of each for supported classes. Tie the three arms to the same field negatives. Avoid a separate unknown class for every unsupported category. Keep category-specific reporting for negative types and collect unrelated Indian captures in a separate, reviewed challenge.
- Run the [six-statistic border and center source diagnostic](training/india_source_probe.py) on matched **training** pairs with the India adapter. Its historical source list is closed. Do not pass new data to the old adapter. Compare full images with standardized leaf-centered crops and limited background perturbation on training only. Reject transforms that erase small lesions or distort color. Analyze exposure, cultivar, phone, framing and partial visibility jointly. Test whether an explicit gate adds utility only after a reliable flat baseline.
- Freeze input convention at RGB, EXIF orientation, bilinear 160 × 160, FP32 0–255 with preprocessing embedded. Hold seed set (2026, 2027, 2028), augmentations, sampled groups, updates, stopping rule and validation farms fixed across MobileNetV3Small and EfficientNetB0. Treat EfficientNetV2B0 as an optional compute comparator. Start with frozen features. Evaluate late-block fine tuning and restrained crop, lighting and blur augmentation as separate ablations. Keep class weighting identical. Use the existing epoch-level recovery, saving exact split, code, weight and configuration hashes.
- Fit temperature on calibration alone. Compare raw and selective supported F1, minimum class recall, accepted accuracy, coverage, confident errors, calibration and unknown acceptance on field validation. Do not nominate a model for the best controlled score. If all arms miss safety or coverage requirements, report no candidate. Inspect failure modes on development examples only.
- Before a free Colab run, prepare a pin-checked adapter and notebook with bounded downloads, SHA checks, deterministic splits, resume, training charts, confusion matrices, calibration, FP32 ONNX parity and aggregate-only output. First verify cells locally. No new run is justified yet. Do not reuse the international notebooks as India entry points.
- After successful external review, test offline latency and peak memory on the actual laptop. Compare INT8 only if FP32 is too costly. Prepare a separate integration review. Expand crops one at a time after tomato validation, starting with potato, rice, wheat, maize, sugarcane, cotton, chilli, mustard and brinjal. None is supported now.

## Other models

Use the [wildlife review](training/india_wildlife.py) only for candidate intake, with private attribution. Recheck live permissions and hashes before further use. The original-audit utility streams public bytes in memory and keeps only aggregate counts. Require observer-disjoint and unseen-species evaluation, expert-adjudicated lookalikes and poor-visibility strata. Do not lower thresholds in response to the old 18/18 rejected result. Never make safety or handling statements from predictions.

For skin, get a site and patient manifest with dermatologist-approved labels, representation, urgent mimics and referral criteria. For oral, link sites across both tasks before selecting participants. Require sufficient buccal and non-buccal cases in each supported class, a view-matched comparison, balanced calibration by site and separate experts to adjudicate variation versus OPMD. The current oral classification pipeline cannot establish cancer diagnosis. Do not label uncertain photographs normal.

## Backbone provenance

Generic [Keras Applications](https://keras.io/api/applications/) ImageNet initialization without classification heads. These cached files are geographically unverified generic priors. They do not establish Indian coverage. Record the exact release and terms again before distribution. Never initialize an India study from a task-specific international checkpoint.

| Keras file in the local cache | Bytes | Measured SHA-256 |
|---|---:|---|
| weights_mobilenet_v3_small_224_1.0_float_no_top_v2.h5 | 4,334,752 | 002803a73df2ab65425267ee2082d1ec213b6aa9716f19ac1a1ed5361239c5f6 |
| efficientnetb0_notop.h5 | 16,705,208 | 0683edcf6151811fb3ddd6f098ac48df644d74592c4919a5acdee1c37554add2 |
| efficientnetv2-b0_notop.h5 | 24,274,472 | fd2529efca107725477325b0a3de53521c37873ba2910a2600a6b26209d95285 |

Keep each domain's manifest, label order, split pin, model and evidence separate. The new candidate bundle check rejects identical binary hashes across submitted scanners. It does not prove independence of differently serialized networks. Require tensor and lineage review, actual ONNX shape validation and parity before any release.

## Implementation update

The [Run All workflows](ML_GUIDE.md#run-all-notebooks-for-the-india-track--25-december-2026) now exist for all four India studies. Every job remains closed. The initial engine implements grouped development assignment, class-balanced frozen encoder comparisons, in-runtime recovery, temperature scaling, validation curves and FP32 parity. A tested source adapter, predeclared power assessment, final analysis and independently authorized outcomes still lie ahead. The earlier training recipe is the target study design, not a completed run.

## Intake follow-up · 28 December 2026

The [training-only capture diagnostic](training/india_source_probe.py) now implements the colour comparison for approved plans. Require sufficient condition, state and phone-model overlap across settings and linked farm groups before interpreting the diagnostic. No real plan has qualified. Next seek new tomato field cohorts that include late blight and disjoint farms. For reptiles seek new observer pools for the krait and wolf snake comparison. For skin verify academic access and the DermaCon-IN taxonomy. For oral research verify CODE permissions and cross-study keys with the Tamil Nadu custodian.

The [Rajasthan detection release](INDIA_DATASET_RESEARCH.md#rajasthan-field-benchmark) contains just eight single-label late blight training frames and no instances for the other two targets. Its noncommercial provenance audit is complete. Verify per-plant linkage and annotations separately, preserve multi-condition cases and keep product data acquisition independent of the restricted benchmark. The [IBP metadata check](training/india_ibp.py) found no eligible photo rights in the eight-species search.

The [additional reptile search](INDIA_DATASET_RESEARCH.md#additional-inaturalist-observations) increased the quality review set to 58 photos with 21 reported species. Keep the five newly represented taxa outside all studies. Resolve the pit viper determinations and seek independent observers for priority pairs. The 17 Western Ghats and Kolkata file links require separate rights and live-status review.

Sikkim and Maharashtra now have locally verified archives matching the [publisher pins](training/india_mendeley.py). Obtain farm, session, plant and reviewer evidence separately.

## Resolution comparison · 29 December 2026

[Training box geometry](FIELD_RESULTS.md#rajasthan-annotation-scale--29-december-2026) justifies a matched 160 vs 224 px comparison on future approved Indian tomato development data. Hold the selected backbone, photo and plant identities, field negatives, initialization, split, optimizer budget and training seed fixed. Use full frames only and preserve the current colour and aspect policy. Do not select regions using ground-truth boxes at inference. Fit calibration separately using only each arm's calibration data and the same rejection rule. Report raw and accepted accuracy, class recall, macro F1, coverage, false acceptance, calibration and paired farm-level intervals on field validation. Measure ONNX FP32 latency and memory on the target CPU. Make no size selection using independent outcomes or the restricted Rajasthan archive.

[Wildlife follow-up](INDIA_DATASET_RESEARCH.md#wildlife-contributor-review--29-december-2026) found 11 species represented by one photo and 14 by one region. Prioritize independent observers of common krait, common wolf snake and the pit viper lookalikes, then expert adjudication. The current 64-photo review cannot support a new classifier.

Prioritize freely accessible natural field originals with tomato diagnoses. The [Sangali and Satara](INDIA_DATASET_RESEARCH.md#sangali-and-satara) masks would require shared parent groups, but subscription access is outside budget. Treat CODE versions 4 and 5 as overlapping sources. Resolve any near-matching clinical image families assigned to different patients locally.

The [synthetic CPU comparison](ML_RESULTS.md#synthetic-cpu-sizing--29-december-2026) supports retaining both resolutions in the development plan. At 224 px with two threads the measured warm p95 was 96.82 ms for MobileNetV3Small and 191.84 ms for EfficientNetB0. Recheck each trained candidate with typical phone files and the intended label count. No input size has been selected.

## Paired validation implementation · 29 December 2026

The [local comparison](training/india_crop_pair.py) uses the approved India engine for two resolutions on each of three matched training arms and both lightweight backbones. A real study needs a reviewed job, exact plan pin and explicit resolution comparison selection. No real job has been opened. Use the [protocol](ML_GUIDE.md#paired-indian-tomato-validation) before requesting a GPU. Independent evaluation stays locked.

### Sikkim and Maharashtra intake

[Checksum and image audits](INDIA_DATASET_RESEARCH.md#verified-indian-tomato-archives--29-december-2026) are complete. Still blocked at group and label verification. Use Sikkim as the priority natural-background lead for source-backed reviews of early blight, late blight, controls and possible mimics. Dapoli is a controlled source with different labels. It cannot supply the missing natural independent farms. Keep development and any future independent source in different collections and states.

### Tomato training and evaluation readiness · 30 December 2026

The sampler now interleaves plants across farms before taking class quotas in each training setting. A single farm still fails. Validation and calibration stay on disjoint field groups. The paired development runner reports both the original operating points and the largest common positive supported coverage achievable without relaxing either one. Artificial, field and controlled validation outcomes cannot establish independent release evidence.

[Framing measurements](FIELD_RESULTS.md#tomato-framing-and-farm-sampling--30-december-2026) justify comparing the current transform to a full-frame 224 px alternative after cohort review. The current stretch contract, validation lock and production configuration remain unchanged.

### Check farm and label overlap before fitting

Review the new [split comparison](FIELD_RESULTS.md#sparse-tomato-farm-partitions--30-december-2026) alongside the original sampling plan. Inspect the farm and state matrices for the same early, late, healthy and unsupported combinations across sources. Prioritize farms that supply more than one condition and independent sites outside development. Extra views of one plant cannot satisfy missing coverage.

### Verify image overlap and camera losses

Run the [orientation check](training/india_crop_copies.py) on the two pinned catalogues for repeatable QC. A reviewed tomato package must also pass development verification after unpacking. Inspect the raw and camera-screened reports together and break down resolution, exposure and contrast losses before comparing sources. The [current checks](FIELD_RESULTS.md#tomato-photo-overlap-and-camera-checks--1-january-2027) found no new verified plant groups.

The [Sikkim-only demonstration](ML_RESULTS.md#sikkim-tomato-comparison--1-january-2027) is a separate educational use of public material. It has no bearing on production acceptance. Keep all 82 examples outside the independent reserve and do not infer plant identity from a missing timestamp.
