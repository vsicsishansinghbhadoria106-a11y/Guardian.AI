# Guardian.AI · Laptop research results

Baseline 17 December 2026 · [Expanded studies on 25 December](#expanded-research--25-december-2026) · Research only · All app classifiers remain disabled

The [field follow-up](FIELD_RESULTS.md) preserves these baseline runs and reports separate development cohorts, gate comparisons, fine-tuning, calibration checks and the unseen-species study. Earlier PlantDoc and wildlife probes now count as development evidence.

**The main finding is the gap between controlled and field-style photos.** On the full crop run, 907 of 942 PlantVillage images were classified correctly. On a separate 48-image PlantDoc stress probe, the model missed every generic tomato leaf in the provisional healthy group. Even after rejection, 17 of 29 accepted answers were wrong. The probe is small and has imperfect labels. These results do not support field use.

## Protocol and decision

- [Dataset versions and exclusions](DATASET_RESEARCH.md) · [How to reproduce](ML_GUIDE.md). Windows CPU, Python 3.12.4, TensorFlow 2.20.0, Keras 3.14.1, NumPy 2.4.6, Pillow 12.2.0 and ONNX Runtime 1.23.2. The Colab notebook separately pins NumPy 2.2.6. Results below were measured locally.
- Frozen ImageNet encoders at 160 × 160. Keras uses its default 224 px pretrained weights at this size. Weighted linear head with training-only normalization, seed 2026, validation early stopping and separate temperature calibration per export. Only crop uses horizontal reflection. The per-domain experiments below use MobileNetV3Small FP32. No fine tuning. No independent clinical or species review.
- Selection used validation macro F1. Pick the smallest within 0.01 of the highest value. The compact crop experiment used 256 train, 80 validation, 80 calibration and 128 test images, run `f9db0524aee2af81bdaa`. Extraction time includes training and validation features. Timing varies with load.

| Compact crop encoder | Parameters with head | Best epoch | Validation macro F1 | Extraction seconds |
|---|---:|---:|---:|---:|
| MobileNetV3Small | 941,428 | 7 | 0.89994 | 37.78 |
| EfficientNetB0 | 4,054,695 | 7 | 0.87485 | 77.05 |
| EfficientNetV2B0 | 5,924,436 | 8 | 0.89984 | 113.92 |

The compact FP32 winner scored 112/128 correct, macro F1 0.872, and 17/48 on PlantDoc, macro F1 0.303. Only that backbone was scaled up on the laptop. The compact split is a subset of the full split, and both runs reused the same external probe. Treat them as related experiments. Use fresh data for subsequent independent validation. The notebook defaults to comparing all three on the larger split.

## Precision and CPU cost

| Full crop export | Model bytes | Source accuracy | Source macro F1 | External accuracy | External macro F1 |
|---|---:|---:|---:|---:|---:|
| FP32 | 3,762,471 | 96.28% | 0.960 | 41.67% | 0.336 |
| Static INT8 | 1,268,644 | 67.62% | 0.596 | 37.50% | 0.250 |

| Precision | Threads | Load + first, ms | Warm median, ms | Warm p95, ms | Sampled peak RSS, MiB |
|---|---:|---:|---:|---:|---:|
| FP32 | 1 | 305.18 | 19.27 | 25.42 | 127.44 |
| FP32 | 2 | 310.12 | 18.90 | 24.31 | 120.61 |
| INT8 | 1 | 637.20 | 29.31 | 31.77 | 63.64 |
| INT8 | 2 | 561.33 | 22.68 | 24.60 | 127.42 |

CPU batch one, 30 warm repeats of one image per combination. Includes decoding, resize and model decision, excludes Streamlit, package imports and network. RSS is whole-process memory sampled at intervals. Page residency and machine activity can move these numbers. Keep FP32 with one thread as the conservative research default. Two threads are slightly faster here. INT8 used fewer bytes but its accuracy loss and slower median rule it out for this candidate.

## Reading the results

Raw precision, recall, F1 and confusion rows include the trained other class. Each row lists counts in the table’s label order. A dash means no defined ratio. In the last column, the last count combines all abstentions, including low confidence and narrow margins. Experimental thresholds are 0.75 and 0.15. Results exclude the separate retake heuristics. Zero errors in a handful of accepted cases cannot establish safety. Calibration negative log likelihood is measured on the data used to fit temperature. The parity sample is one calibration image per class.

## Tomato leaves

Run 16facb39d9b4ba37b2e2 · split SHA-256 5f123dc34d3c8ca7d58ca062244ad2cfadbc9f6115abe10c27453cb012b5c6d0

Train / validation / calibration / held out 2604/551/555/942. Best epoch 10, validation macro F1 0.944. Temperature 0.759, calibration negative log likelihood 0.149 → 0.139. Maximum absolute FP32 logit difference across 4 parity examples 1.4e-05.

### Held-out examples

Raw correct 907/942 (96.3%), macro F1 0.960. Known inputs accepted 561/611. False accepts on other inputs 1/331. Wrong among accepted 11/562.

| True label | n | Precision | Recall | F1 | Raw row | After rejection |
|---|---:|---:|---:|---:|---|---|
| early_blight | 215 | 0.974 | 0.888 | 0.929 | 191, 13, 5, 6 | 168, 8, 2, 37 |
| late_blight | 172 | 0.928 | 0.971 | 0.949 | 2, 167, 0, 3 | 0, 161, 0, 11 |
| healthy | 224 | 0.970 | 0.996 | 0.982 | 0, 0, 223, 1 | 0, 0, 222, 2 |
| other | 331 | 0.970 | 0.985 | 0.978 | 3, 0, 2, 326 | 0, 0, 1, 330 |

### PlantDoc stress probe

Raw correct 20/48 (41.7%), macro F1 0.336. Known inputs accepted 23/36. False accepts on other inputs 6/12. Wrong among accepted 17/29.

| True label | n | Precision | Recall | F1 | Raw row | After rejection |
|---|---:|---:|---:|---:|---|---|
| early_blight | 12 | 0.387 | 1.000 | 0.558 | 12, 0, 0, 0 | 10, 0, 0, 2 |
| late_blight | 12 | 1.000 | 0.250 | 0.400 | 6, 3, 0, 3 | 5, 2, 0, 5 |
| healthy | 12 | — | 0.000 | 0.000 | 6, 0, 0, 6 | 6, 0, 0, 6 |
| other | 12 | 0.357 | 0.417 | 0.385 | 7, 0, 0, 5 | 6, 0, 0, 6 |

### Unrelated images and the cost of extra rejection

The original FP32 confidence and margin rule accepted 81 of 96 wildlife photos. It assigned 69 early blight, six late blight and six healthy. Twelve other photos were uncertain and three were recognized as unsupported. A photo-quality check cannot replace a domain check.

[Exploratory follow-up](training/domain_study.py) uses one normalized centroid for each supported class from training embeddings. Score each photo by its highest cosine similarity to a centroid. Set the lower fifth percentile cutoff using only the 344 supported calibration examples. This gave 0.79369. The feature comparison used the existing model's penultimate output in memory. No weights, bundle or app decisions changed. The study followed inspection of failures and reused the same test sources. It needs fresh independent confirmation.

| Sample | Supported accepted before → after | Other falsely accepted before → after | Errors among all accepted before → after |
|---|---|---|---|
| PlantVillage | 561/611 → 528/611 | 1/331 → 1/331 | 11/562 → 11/529 |
| PlantDoc | 23/36 → 1/36 | 6/12 → 0/12 | 17/29 → 0/1 |
| Indian wildlife | No supported inputs | 81/96 → 0/96 | 81/81 → no answers |

**Reject this gate for deployment.** It withheld 35 of 36 supported PlantDoc examples. It also removed 33 correct controlled decisions without removing a single controlled error. Collect diverse field examples, more realistic unrelated objects and an untouched site test before making a new decision.

## Indian lizards

Run 018bc911332409b1088f · split SHA-256 5c3e3dfe1155b2bf5731634b025c4b653af2efa1462d0c0d630263d2b9c30d26

Train / validation / calibration / held out 51/12/12/21. Best epoch 4, validation macro F1 0.589. Temperature 0.380, calibration negative log likelihood 0.966 → 0.896. Maximum absolute FP32 logit difference across 3 parity examples 2.3e-06.

### Held-out examples

Raw correct 13/21 (61.9%), macro F1 0.629. Known inputs accepted 3/14. False accepts on other inputs 0/7. Wrong among accepted 0/3.

| True label | n | Precision | Recall | F1 | Raw row | After rejection |
|---|---:|---:|---:|---:|---|---|
| Psammophilus dorsalis | 7 | 1.000 | 0.571 | 0.727 | 4, 2, 1 | 1, 0, 6 |
| Eutropis carinata | 7 | 0.500 | 0.714 | 0.588 | 0, 5, 2 | 0, 2, 5 |
| other | 7 | 0.571 | 0.571 | 0.571 | 0, 3, 4 | 0, 0, 7 |

The 96 photos are observer-grouped, with two supported lizard species and two other lizard species. Only three of 14 supported views survived the decision rule. No geographic holdout, snakes or venom prediction.

## Skin benchmark

Run 13473dcb6059a80a5a7d · split SHA-256 b32c12afe09c984948c59138d986f058e8ccf223f0cfd9cfd2d44de1e347ba0f

Train / validation / calibration / held out 151/32/32/54. Best epoch 5, validation macro F1 0.709. Temperature 0.832, calibration negative log likelihood 0.846 → 0.842. Maximum absolute FP32 logit difference across 3 parity examples 2.5e-06.

### Held-out examples

Raw correct 35/54 (64.8%), macro F1 0.652. Known inputs accepted 6/37. False accepts on other inputs 0/17. Wrong among accepted 1/6.

| True label | n | Precision | Recall | F1 | Raw row | After rejection |
|---|---:|---:|---:|---:|---|---|
| ACK | 18 | 0.542 | 0.722 | 0.619 | 13, 2, 3 | 5, 0, 13 |
| BCC | 19 | 0.688 | 0.579 | 0.629 | 8, 11, 0 | 1, 0, 18 |
| other | 17 | 0.786 | 0.647 | 0.710 | 3, 3, 11 | 0, 0, 17 |

The first shard of the Brazilian PAD-UFES-20 benchmark supplies a convenience sample of one image per person. ACK denotes actinic keratosis and BCC denotes basal cell carcinoma in the [source taxonomy](https://data.mendeley.com/datasets/zr7vgbcyr2/1). Other includes serious conditions. After rejection the model produced **zero correct BCC answers** across 19 reference cases. No clinical conclusions or Indian population claims are justified.

## Oral camera views

Run b126acd61cc1e005bb40 · split SHA-256 e48ca61a9482e7ed0bb26e4406f26a5f6aa1149478656f2d36900f3d353a4440

Train / validation / calibration / held out 131/28/28/29. Best epoch 2, validation macro F1 0.930. Temperature 0.100, calibration negative log likelihood 0.655 → 0.121. Maximum absolute FP32 logit difference across 3 parity examples 3e-06.

### Held-out examples

Raw correct 27/29 (93.1%), macro F1 0.921. Known inputs accepted 20/21. False accepts on other inputs 0/8. Wrong among accepted 0/20.

| True label | n | Precision | Recall | F1 | Raw row | After rejection |
|---|---:|---:|---:|---:|---|---|
| dorsal_tongue | 12 | 1.000 | 1.000 | 1.000 | 12, 0, 0 | 12, 0, 0 |
| ventral_tongue | 9 | 0.889 | 0.889 | 0.889 | 0, 8, 1 | 0, 8, 1 |
| other | 8 | 0.875 | 0.875 | 0.875 | 0, 1, 7 | 0, 0, 8 |

Only unannotated normal mouth views from SMART-OM were used. The 29 test photos came from the World Vision camp. The comparison is between the upper and lower surfaces of the tongue and other views. It does not measure lesion detection. A small single-site test cannot establish robustness across cameras, ages or conditions. No patient-level outputs or model files from either health benchmark are retained.

## Decision for the app

Keep all four entries in the release registry empty. The preview continues to provide local photo checks and educational help. New research requires a separate data and evaluation plan, including unseen sources, real-world negatives, performance across relevant subgroups, provenance and independent domain review. See the [roadmap](ROADMAP.md).

## Expanded research · 25 December 2026

### Indian snakes and lizards

[New experiment](training/india_reptiles.py) · [India notebook](notebooks/Guardian_AI_Reptile_India.ipynb). The source and split counts are in the [ledger](DATASET_RESEARCH.md). The local MobileNetV3Small FP32 graph used 3,769,850 bytes. Maximum absolute parity error was 0.00000269 or less on the calibration examples. The seven-output raw macro F1 was 0.399351. With the existing rejection policy, all 18 supported photos and all 16 unseen photos were rejected. Supported recall was zero for every target. Accepted accuracy was undefined. The seven-label macro F1 including the rejection label was 0.091429. A system with zero coverage has no identification utility. The 95% Wilson upper bounds are 17.6% for supported coverage and 19.4% for acceptance of unseen species. The latter cannot establish reliable rejection across taxa.

Before rejection, 2/3 wolf snake photos and 1/3 krait photos had the matching top label. One wolf snake was assigned to krait and none of the three kraits was assigned to wolf snake. Both groups had zero accepted answers after rejection. Three photos per target cannot estimate error reliably. Never infer handling safety or venom status. These results are now development evidence. Obtain fresh observers and expert-reviewed lookalike groups before an independent comparison.

### India FP32 laptop timing

[CPU benchmark](guardian_ml/benchmark.py) · Windows, ONNX Runtime 1.23.2. Each fresh process used one existing public validation image, 30 warm runs and 20 ms RSS sampling. Timings include decode, preprocessing and decision. Other tests were active. Treat these as observations under load. Repeat with more images on an idle machine before choosing a runtime default.

| Threads | Load and first call (ms) | Warm median (ms) | Warm p95 (ms) | Sampled process peak (MiB) |
|---:|---:|---:|---:|---:|
| 1 | 1272.39 | 32.28 | 35.84 | 101.18 |
| 2 | 584.73 | 46.10 | 97.06 | 128.52 |

One thread cost less memory and gave more consistent warm latency in this run. This measures a research process without the interface. It provides no evidence of species identification reliability.

### Oral image categories

[Separate condition study](notebooks/Guardian_AI_Oral_Conditions.ipynb) · [existing camera-view study](notebooks/Guardian_AI_Oral_Views.ipynb). The new pilot used a single original per retained code. Site, framing and collection differences could drive predictions. No oral cancer examples entered the model. The normalized outputs are image folder categories without a patient-level interpretation.

| Role | Variation | OPMD | Normal-folder rejection target | Total |
|---|---:|---:|---:|---:|
| Training | 40 | 15 | 109 | 164 |
| Validation | 8 | 3 | 24 | 35 |
| Calibration | 8 | 3 | 24 | 35 |
| Camp W test | 11 | 26 | 9 | 46 |

FP32 maximum absolute parity error was below 0.000001. The selective confusion matrix recorded 0/11 variation and 2/26 OPMD correctly accepted. All nine normal-folder controls were rejected. Only 2/37 supported photos were accepted. The three-label macro F1 was 0.160827 after rejection. The 95% Wilson interval for supported coverage is 1.5–17.7%. For control acceptance it is 0–29.9%. The intervals assume independent trials within this small camp sample. Tiny coverage rules out screening use. Temporary source files and model weights were scoped to the experiment directory. Only the aggregate report was saved locally.

### Expanded skin study

[Skin notebook](notebooks/Guardian_AI_Skin_Expanded.ipynb) · [patient and licence checks](DATASET_RESEARCH.md). Metadata preparation and group checks cover the new 1,104-patient pool. No expanded skin training score, external HIBA evaluation or clinical approval is claimed. Run this next if using Colab for a new experiment. Never convert the rejection label into a statement that a condition is harmless.

### Crop study

The [T4 cross-check and matched-source comparison](FIELD_RESULTS.md) preserve the earlier experiment. The smaller comparison did not nominate a model. Validation and calibration have field examples but no verified farm separation. More independent farms and reviewed labels take priority over a repeat fit.

## What rejection removed · 25 December 2026

The [aggregate review](training/decision_review.py) compares the original top label and the decision after withholding uncertain answers. The rows below reuse the previous experiments. No image, threshold, class or model changed. Here macro F1 averages the **supported labels only**. This differs from the earlier tables that include a rejection class.

| Development test | Correct top label on supported photos | Correct answers withheld | Unsupported photos with supported top label | Unsupported accepted | Supported macro F1 after rejection |
|---|---:|---:|---:|---:|---:|
| SMART-OM camp W | 27/37 | 25/27 | 4/9 | 0/9 | 0.0714 |
| India reptiles | 10/18 | 10/10 | 11/16 | 0/16 | 0 |

In camp W, 8/11 variation images had OPMD as the highest-scoring category. Of the 26 OPMD images, 25 had a matching top label but only two survived rejection. The calibration sample includes just three OPMD examples. A broad reduction in the threshold could expose serious misclassifications. The next clinical work is category and site review, including anatomy, without reusing camp W to set a threshold.

The six target species have three examples each. Before rejection the two lizards accounted for 6/6 correct and the four snakes for 4/12. Among the three rat snake photos there were zero matching top labels. The cobra group had one matching top label. Resolving the snake confusions and expanding the unseen-species set must precede any threshold discussion. The merged unsupported row cannot establish species-specific error rates. No handling or safety inference is supported.

Skin Expanded remains on the existing pinned revision. Its aggregate checker can validate each label count against the patient-fold ceiling, account for exclusions, compare the two confusion matrices, and detect inconsistent coverage, rejection and uncertainty counts. Tests for this path use synthetic counts. No real expanded skin score is included.

## India evidence review · 25 December 2026

No new model was trained or scored. The earlier Brazilian skin aggregate has labels ACK, BCC and unknown. It cannot stand in for the five-output Skin Expanded run. No matching expanded aggregate was located. Do not infer clinical readiness.

The pinned SMART-OM ZIP directory gave **289** condition and **229** anatomical framing participant codes before pixel QC. All 229 framing codes also appear in the condition selection and 22 chosen files coincide. The earlier 280 retained condition groups are a different, post-filter count. All 15 selected training OPMD examples and all three calibration OPMD examples before QC were left or right buccal views. In the publication, 113 of 125 OPMD photographs are buccal. A training-only majority label for each view matched 24/36 development validation labels, exactly the same as a single majority label. This check reveals sampling imbalance but cannot attribute the 25 withheld correct answers to camera angle or separate confidence and margin effects. No camp W outcome was used for this check. Obtain matched views and representative calibration across separate patients and sites.

The [wildlife intake](INDIA_DATASET_RESEARCH.md) is separate from the 128-photo historical experiment. No new species result, new medical result, active model or independent test result is claimed.

## Automation and source QC · 25 December 2026

Local synthetic smoke testing completed a two-epoch MobileNetV3Small feature, head, calibration and FP32 ONNX workflow, with three synthetic validation inputs checked for numerical parity and equal decisions. Temporary test weights were discarded. No real classifier was trained or evaluated and no Indian accuracy was measured. The [observation and burst audit](INDIA_DATASET_RESEARCH.md#indian-tomato-observations-and-capture-time-audit) is independent of fitting. All previous benchmarks retain their original interpretation.

The local [clinical linkage audit](training/india_clinical_audit.py) checks for shared patient, visit, site, sequence or related photographs between historical and proposed studies. It also flags framing participants crossing roles in oral condition research. Only pseudonymous linkage metadata may enter. The checker rejects outcome fields, suppresses small counts and cannot authorize training. Tests used synthetic records only.

## India intake checks · 28 December 2026

No new classifier training, patient evaluation or independent scores. The [source review](INDIA_DATASET_RESEARCH.md#india-source-review--28-december-2026) now covers 49 wildlife QC originals. They remain outside every training and test split. Skin and oral audit changes were tested with synthetic pseudonyms. Neither clinical source contributed photographs.

[Follow-up intake](INDIA_DATASET_RESEARCH.md#additional-inaturalist-observations) increased the wildlife QC total from 49 to 58, with nine newly verified originals from five additional species. No classifier outputs were generated.

On 29 December the reptile review reached 64 photos. A separate verification repeated the initial 17 original checks without adding them a second time. No training, scoring or independent evaluation. See the [coverage limitations](INDIA_DATASET_RESEARCH.md#wildlife-contributor-review--29-december-2026).

The [CODE publication comparison](INDIA_DATASET_RESEARCH.md#oral-release-overlap-and-clinical-privacy) found four matching file declarations. There is no new verified patient count, independent assessment or clinical classifier result.

## Synthetic CPU sizing · 29 December 2026

[Reproduction script](training/india_size_bench.py). Local engineering test on the target Windows 10 Home laptop with AMD A4-7210, 8 GB installed, about 6.91 GiB OS-visible. Python 3.12.4, NumPy 2.4.6, Pillow 12.2.0, psutil 7.1.3, Keras 3.14.1, TensorFlow 2.20.0, tf2onnx 1.17.0, ONNX 1.19.1, opset 17, ONNX Runtime 1.23.2. Local NumPy differs from the notebook pin (2.2.6). Single active FP32 graph per worker. The script uses the local generic ImageNet weights pinned by digest and seeded synthetic four-output heads. No task-specific training, user images, clinical inputs, protected tests, release candidates or model installation. These ImageNet weights have no India-only provenance.

Each worker receives the same deterministic 1280 × 960 synthetic JPEG held in memory. The end-to-end timing includes decoding, orientation, RGB conversion, bilinear resize, brightness and contrast checks, validated ONNX inference and decision processing. It excludes file upload, camera UI, application startup and report rendering. Runtime-only timing includes the ONNX call and input/output validation. Initialization includes reading and hashing the temporary ONNX, session creation and first end-to-end run after imports. New process per row, no OS disk-cache flush. Each row has 10 additional warm-ups and 100 warm measurements. Peak increase in resident memory is sampled every 10 ms against the pre-load worker baseline and can miss short peaks.

| Backbone | Pixels | Threads | Graph MiB | Init + first ms | End-to-end median / p95 ms | Runtime median / p95 ms | Peak increase MiB |
|---|---:|---:|---:|---:|---:|---:|---:|
| MobileNetV3Small | 160 | 1 | 3.59 | 2689.18 | 72.36 / 98.55 | 14.09 / 16.48 | 31.04 |
| MobileNetV3Small | 160 | 2 | 3.59 | 376.88 | 69.38 / 74.52 | 11.39 / 13.47 | 31.91 |
| MobileNetV3Small | 224 | 1 | 3.59 | 313.73 | 93.66 / 126.5 | 27.59 / 43.3 | 32.57 |
| MobileNetV3Small | 224 | 2 | 3.59 | 387.41 | 81.52 / 96.82 | 19.34 / 25.78 | 32.21 |
| EfficientNetB0 | 160 | 1 | 15.33 | 690.51 | 151.78 / 162.87 | 94.18 / 101.97 | 60.05 |
| EfficientNetB0 | 160 | 2 | 15.33 | 618.57 | 120.98 / 163.99 | 62.13 / 92.87 | 59.83 |
| EfficientNetB0 | 224 | 1 | 15.33 | 919.72 | 250.06 / 283.46 | 187.98 / 222.46 | 57.6 |
| EfficientNetB0 | 224 | 2 | 15.33 | 690.24 | 177.56 / 191.84 | 116.87 / 130.86 | 57.55 |

The first attempt stopped at EfficientNetB0 when the CPU runtime detected two extra normalization inputs. Both were disconnected after constant folding. The table uses only the complete repeat with [checked export](training/india_runner.py). Keras loads its generic MobileNetV3Small 224 weights even for the 160 graph. The maximum absolute FP32 logit error against Keras across all eight checks was 4.77 × 10⁻⁷ (rounded). Each check used the same single synthetic image and both paths made the same synthetic decision.

At two threads, changing from 160 to 224 px added 12.14 ms to the warm median for MobileNetV3Small and 56.58 ms for EfficientNetB0. Both 224 px configurations warrant a [matched field comparison](INDIA_MODEL_ROADMAP.md#resolution-comparison--29-december-2026). The measured graph sizes, sampled memory increases and warm times were inside the proposed [engineering budgets](MODEL_ACCEPTANCE_CRITERIA.md#offline-gate) in this run. Initialization varied widely, with 2.69 s for the first configuration. File caching, execution order, temperature, camera resolution and other applications can change the timings. Recheck every trained export with representative permitted inputs. No model accuracy, generalization, calibration or release decision follows from this test.

The [Indian archive audit](FIELD_RESULTS.md#indian-source-quality-checks--29-december-2026) measures basic input compatibility only. No new fit, accuracy estimate or replacement for the earlier external result.

The [tomato geometry and sampling study](FIELD_RESULTS.md#tomato-framing-and-farm-sampling--30-december-2026) includes measured input dimensions and a synthetic selection comparison only. The historical external F1 is unchanged and there are no new classifier scores.

## Synthetic Indian tomato integration check · 31 December 2026

On 30 December we ran the [offline integration test](tests/smoke_india_tomato.py) with generated JPEG textures on CPU using Python 3.12.4. The synthetic assignment retained eight training representatives in the field arm, eight calibration inputs and eight validation inputs. The reserve contained metadata only. All four graphs were distinct and yielded the same decisions as their native reference on all eight validation textures each.

| Frozen ImageNet encoder | Input | Largest absolute FP32 logit error |
|---|---:|---:|
| MobileNetV3Small | 160 | 0.000001392 |
| MobileNetV3Small | 224 | 0.000001528 |
| EfficientNetB0 | 160 | 0.000003338 |
| EfficientNetB0 | 224 | 0.000012517 |

Values rounded upward to nine decimal places. The four export and paired comparison checks together took about 992 seconds on this run. Keras reported its existing graph reset warning and used the default 224 pretrained weights for the 160 MobileNet input. These measurements cover the software path. There is no trained Indian disease candidate or estimate of real-world accuracy. No model, test data or calibration state was retained.

## Tomato validation checks · 1 January 2027

The India notebook previously displayed results before the offline camera checks. It now keeps all validation frames for FP32 parity and raw confusion, then applies the scanner's resolution, exposure and contrast rules to the final report. The paired study uses the same checks. In a synthetic runner test all four small images required a retake. All four still counted for parity, supported coverage was zero and accepted accuracy was undefined. The generated plot used all four entries in both matrices. This was a software test with simulated logits. No disease model was trained or evaluated.

## Calibration sensitivity · 1 January 2027

Repeated one synthetic error in a fixture with eight plants across four labels. Seven plants received correct logits of 4 for their class and zero elsewhere. The eighth received 4 for a wrong class. Adding 0, 1, 4 and 15 extra frames of that plant changed the photo-weighted temperature to 1.3183, 1.7378, 2.7542 and 10.0 respectively. The one-frame-per-plant check stayed at 1.3183. This illustrates the effect of bursts on calibration. It provides no evidence about the right temperature for Indian tomatoes.

## Sikkim tomato comparison · 1 January 2027

The crop scanner has an offline, closed demonstration on **82 original tomato JPEGs** from [Kishor Chettri, Rupert Anand Yumlembam, Biswaraj Sen and Palash Ghosal, Sikkim Solanaceae Leaf Image Dataset v3](https://doi.org/10.17632/4wz7zbk635.3), Mendeley Data, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We confirmed the public record and local archive against the publisher SHA-256. The research licence allows this attributed comparison. No request or payment was needed. Images remain local. Resized previews and feature vectors are derived from the originals.

**Method.** A frozen ImageNet MobileNetV3Small produced 576-dimensional features from 224-pixel RGB inputs. No task-specific fitting. Each query is excluded along with any linked orientation variants and known same-camera, same-day photos. Seventeen timestamped photos form one exclusion group. The other 65 lack usable camera and date evidence. Unknown links between plants, sessions and farms can persist. These 66 comparison groups are **not** verified independent groups. There was no protected test, calibration or threshold tuning. Do not reuse these 82 images as independent evidence.

The app checks exact file membership by SHA-256, computes a cosine nearest neighbour from local features and verifies the result against the pinned comparison index. Only the other photo supplies the estimated label. The actual folder label appears separately, including disagreements. All 82 queries returned a comparison. The two labels agreed on **48/82** images (58.54%, seven-class macro F1 0.5471). Of 41 queries bearing the three original target labels, 28 agreed. These are descriptive within-collection results. The labels lack verified plant-level pathology review. Real-world accuracy is unknown.

Rows are publisher labels. Columns are predicted labels in the same order. Each value is a photo count.

| Label | Early | Late | Healthy | Mosaic | Target | Septoria | Bacterial | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Early blight | 12 | 0 | 0 | 1 | 1 | 0 | 0 | .857 | .857 | .857 |
| Late blight | 0 | 9 | 1 | 6 | 0 | 0 | 1 | .750 | .529 | .621 |
| Healthy | 0 | 1 | 7 | 1 | 0 | 0 | 1 | .538 | .700 | .609 |
| Mosaic virus | 0 | 1 | 3 | 14 | 4 | 0 | 0 | .483 | .636 | .549 |
| Target spot | 1 | 0 | 0 | 6 | 2 | 0 | 0 | .286 | .222 | .250 |
| Septoria leaf spot | 1 | 0 | 1 | 1 | 0 | 2 | 1 | 1.000 | .333 | .500 |
| Bacterial spot | 0 | 1 | 1 | 0 | 0 | 0 | 2 | .400 | .500 | .444 |

All 82 original byte sequences matched and 82 altered copies were rejected by the membership check. These are software checks only. General unknown-image performance is unmeasured. In particular, six photographs with other published labels had a healthy nearest neighbour. The demo cannot advise a grower or diagnose a new leaf. The release registry and study approvals remain empty.

## New crop photos · 2 January 2027

See [prototype results](CROP_REAL_WORLD_TEST_REPORT.md) and the [per-case ledger](CROP_EXTERNAL_TEST_RESULTS.csv). The CLIP-only crop filter withheld 74/74 names. The optional hybrid workflow matched 60 of 74, made one incorrect identification and withheld 13. A broad visible concern and a supported cause are separate outcomes. No supervised training, release or general disease accuracy claim.
