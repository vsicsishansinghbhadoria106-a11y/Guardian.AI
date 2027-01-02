# Guardian.AI · Field reliability results

CPU baseline 17 December 2026 · [Matched transfer on 25 December](#matched-source-comparison--25-december-2026) · Private research · All four classifier releases remain disabled

**Rejection improved, but field predictions remain unreliable.** The frozen mixed MobileNetV3Small reduced false accepts on unrelated inputs from 92/142 to 3/142. On the 96-photo Waykule comparison the share of correct accepted answers rose from 27.2% to 48.3%, while the number of correct answers fell from 22 to 14. It rejected 46 of 72 supported photos. A second head rejected all 142 unrelated inputs but rejected 69 of 72 supported field photos. A zero count on this small benchmark gives an upper 95% bound of 2.6% even under an independent binomial model. Keep the gate experimental.

[Data rights and counts](DATASET_RESEARCH.md) · [Training and recovery](ML_GUIDE.md) · [Original results](ML_RESULTS.md) · [Research notebook](notebooks/Guardian_AI_Crop_Field.ipynb)

## What was measured

- The original FP32 run (16facb39d9b4ba37b2e2) used the full retained PlantVillage training data. Here we keep its graph and temperature intact, apply the same research quality screen as the new heads and optionally pair it with a separate domain classifier. The original and new training sizes differ. Treat this as a practical reference. The matched augmentation and encoder controls below address a different question.
- The PV control uses 256 controlled photos. Mixed training adds 98 Sri Lankan field originals after grouping and 126 photographer-separated negatives, for 480 photos. New frozen heads have two training views per source. Use the same augmentation settings, weighting rule, stopping protocol, image size and seed. The control selects on 80 PV validation photos. Mixed and domain select on those 80 plus 28 Open Images photos. For each new head fit temperature on the same separate 108-image calibration partition. Validation and calibration lack positive field images. The control temperature of 4.786 makes it reject every example at these fixed thresholds. This is a failed control, never an achievement.
- The tuned run starts from the mixed and domain heads, trains six epochs and selects epoch three on validation. Validation macro F1 rises from 0.894 to 0.915. Waykule macro F1 after rejection falls from 0.270 to 0.169. On 36 PlantDoc examples, the frozen and tuned heads each get only four accepted answers right. No training recipe has established reliable field generalization. Calibration also transfers poorly. On Waykule the frozen mixed condition head's ECE rises from 0.204 to 0.271 after temperature scaling.
- All paths check decode, minimum side 96, 160 px grayscale mean 35–225, contrast ≥10 and Laplacian variance ≥12. These are research heuristics. The application checks are unchanged. The flat rule rejects an unsupported top label, confidence below 0.75 or a top-two margin below 0.15. The additional gate requires plant probability ≥0.70 and conditional tomato probability ≥0.75. It uses a second three-way classifier over tomato, other plant and other. The two new heads share one pass. The original reference plus gate requires two passes. These operating points have no release status.
- The 1,098 development rows are split 480/108/108/128/36/96/142 for training, validation, calibration, controlled, PlantDoc, Waykule and unrelated inputs. Membership and image checks are reproducible. The separate 29-image Bangladesh reserve was deduplicated and frozen without scoring. It contains no blight examples. PlantDoc no longer uses generic leaves as verified healthy targets.
- Development SHA-256 `04ef4c466213e1fd9ff7486b4f49f5835e92ca77dabc2dd66901615b849bf791`. Reserved SHA-256 `80d5db9d30ed49edd1f97eae8c01f61d88707d4584eaa6812c460d57bce006ef`. MobileNetV3Small run `ec1ca9809c3ae1eb8610`. The image data and results stay outside Git.

## Frozen encoder comparison

Three frozen encoders, identical training and selection partitions, ImageNet weights and 160 px input. Time is cumulative CPU feature extraction for train and validation, excluding setup. The domain score is a different three-class task. The PV score uses just the PV validation subset. Compare architectures within each column.

| Encoder | Encoder parameters | Extraction, s | PV F1 | Mixed F1 | Domain F1 | Mixed best epoch | Run |
|---|---:|---:|---:|---:|---:|---:|---|
| MobileNetV3Small | 939,120 | 163.80 | 0.8603 | 0.8939 | 0.9429 | 11 | ec1ca9809c3ae1eb8610 |
| EfficientNetB0 | 4,049,571 | 192.01 | 0.9115 | 0.9158 | 0.9843 | 9 | 9edb000db20bdc9efba7 |
| EfficientNetV2B0 | 5,919,312 | 216.13 | 0.9003 | 0.8564 | 0.9362 | 6 | 1752a1621b729daca101 |

EfficientNetB0 led the mixed frozen heads by 0.022 validation macro F1 over MobileNetV3Small. It was selected for an additional export using the same 0.01 tolerance for smaller encoders. Only MobileNetV3Small was fine-tuned locally. Comparing its tuned score with the two frozen alternatives cannot decide the three-way fine-tuning experiment. The separate notebook supports the full three-encoder fine-tuning comparison on a free GPU.

On Waykule, the frozen EfficientNetB0 mixed model answered 40/96 with 14 correct and rejected 40/72 supported photos. It accepted 8/24 unsupported field inputs and 0/142 unrelated inputs. Adding the gate left 3 correct answers among 15 accepted, with 60/72 supported photos withheld, 3/24 false accepts on the field subset and 0/142 on unrelated inputs. Its field macro F1 was 0.251 before adding the gate. Retain the smaller MobileNetV3Small FP32 reference for repeatable laptop comparisons. Neither encoder is ready for app use.

## Decision comparison

Original, PV control, Mixed and Tuned use MobileNetV3Small. B0 uses the mixed EfficientNetB0 graph. All metrics below derive from CPU ONNX predictions. Coverage divides all accepted inputs by all inputs. Accepted accuracy includes every unsupported input answered in error. False acceptance uses unsupported inputs as its denominator. False rejection uses all supported photos, including those that fail quality. Recall counts rejected positives as misses. Macro F1 averages supported classes with reference examples. E, L and H denote early blight, late blight and publisher-labelled healthy. A dash means an undefined ratio. The local JSON contains numerator, denominator and 95% Wilson interval for each rate. Intervals in the tables are descriptive. Unknown plant, farm and photographer correlations can make the intervals optimistic.

### External field photos · Waykule

| Run | Coverage | Correct when accepted [95% CI] | False accepts | False rejects | Recall E / L / H | Macro F1 |
|---|---:|---|---:|---:|---|---:|
| Original | 81/96 (84.4%) | 22/81 (27.2%) [18.7–37.7%] | 20/24 (83.3%) | 11/72 (15.3%) | 0.875 / 0.042 / 0.000 | 0.167 |
| Original + gate | 8/96 (8.3%) | 4/8 (50.0%) [21.5–78.5%] | 2/24 (8.3%) | 66/72 (91.7%) | 0.167 / 0.000 / 0.000 | 0.083 |
| PV control | 0/96 (0.0%) | — | 0/24 (0.0%) | 72/72 (100.0%) | 0.000 / 0.000 / 0.000 | 0.000 |
| Mixed | 29/96 (30.2%) | 14/29 (48.3%) [31.4–65.6%] | 3/24 (12.5%) | 46/72 (63.9%) | 0.125 / 0.167 / 0.292 | 0.270 |
| Mixed + gate | 3/96 (3.1%) | 2/3 (66.7%) [20.8–93.9%] | 0/24 (0.0%) | 69/72 (95.8%) | 0.042 / 0.000 / 0.042 | 0.052 |
| Tuned | 22/96 (22.9%) | 8/22 (36.4%) [19.7–57.0%] | 3/24 (12.5%) | 53/72 (73.6%) | 0.125 / 0.042 / 0.167 | 0.169 |
| Tuned + gate | 3/96 (3.1%) | 1/3 (33.3%) [6.1–79.2%] | 0/24 (0.0%) | 69/72 (95.8%) | 0.042 / 0.000 / 0.000 | 0.027 |
| B0 | 40/96 (41.7%) | 14/40 (35.0%) [22.1–50.5%] | 8/24 (33.3%) | 40/72 (55.6%) | 0.083 / 0.208 / 0.292 | 0.251 |
| B0 + gate | 15/96 (15.6%) | 3/15 (20.0%) [7.0–45.2%] | 3/24 (12.5%) | 60/72 (83.3%) | 0.000 / 0.042 / 0.083 | 0.072 |

### PlantDoc development photos

| Run | Coverage | Correct when accepted [95% CI] | False accepts | False rejects | Recall E / L / H | Macro F1 |
|---|---:|---|---:|---:|---|---:|
| Original | 23/36 (63.9%) | 12/23 (52.2%) [33.0–70.8%] | 6/12 (50.0%) | 7/24 (29.2%) | 0.833 / 0.167 / — | 0.446 |
| Original + gate | 13/36 (36.1%) | 6/13 (46.2%) [23.2–70.9%] | 6/12 (50.0%) | 17/24 (70.8%) | 0.417 / 0.083 / — | 0.285 |
| PV control | 0/36 (0.0%) | — | 0/12 (0.0%) | 24/24 (100.0%) | 0.000 / 0.000 / — | 0.000 |
| Mixed | 12/36 (33.3%) | 4/12 (33.3%) [13.8–60.9%] | 2/12 (16.7%) | 14/24 (58.3%) | 0.083 / 0.250 / — | 0.243 |
| Mixed + gate | 7/36 (19.4%) | 2/7 (28.6%) [8.2–64.1%] | 2/12 (16.7%) | 19/24 (79.2%) | 0.000 / 0.167 / — | 0.125 |
| Tuned | 10/36 (27.8%) | 4/10 (40.0%) [16.8–68.7%] | 2/12 (16.7%) | 16/24 (66.7%) | 0.083 / 0.250 / — | 0.253 |
| Tuned + gate | 9/36 (25.0%) | 3/9 (33.3%) [12.1–64.6%] | 2/12 (16.7%) | 17/24 (70.8%) | 0.000 / 0.250 / — | 0.176 |
| B0 | 18/36 (50.0%) | 7/18 (38.9%) [20.3–61.4%] | 5/12 (41.7%) | 11/24 (45.8%) | 0.083 / 0.500 / — | 0.375 |
| B0 + gate | 15/36 (41.7%) | 6/15 (40.0%) [19.8–64.3%] | 4/12 (33.3%) | 13/24 (54.2%) | 0.083 / 0.417 / — | 0.337 |

### Controlled photos · PlantVillage

| Run | Coverage | Correct when accepted [95% CI] | False accepts | False rejects | Recall E / L / H | Macro F1 |
|---|---:|---|---:|---:|---|---:|
| Original | 83/128 (64.8%) | 82/83 (98.8%) [93.5–99.8%] | 0/32 (0.0%) | 13/96 (13.5%) | 0.750 / 0.875 / 0.938 | 0.914 |
| Original + gate | 77/128 (60.2%) | 77/77 (100.0%) [95.2–100.0%] | 0/32 (0.0%) | 19/96 (19.8%) | 0.656 / 0.813 / 0.938 | 0.886 |
| PV control | 0/128 (0.0%) | — | 0/32 (0.0%) | 96/96 (100.0%) | 0.000 / 0.000 / 0.000 | 0.000 |
| Mixed | 69/128 (53.9%) | 64/69 (92.8%) [84.1–96.9%] | 1/32 (3.1%) | 28/96 (29.2%) | 0.406 / 0.656 / 0.938 | 0.756 |
| Mixed + gate | 64/128 (50.0%) | 61/64 (95.3%) [87.1–98.4%] | 0/32 (0.0%) | 32/96 (33.3%) | 0.406 / 0.594 / 0.906 | 0.744 |
| Tuned | 70/128 (54.7%) | 65/70 (92.9%) [84.3–96.9%] | 1/32 (3.1%) | 27/96 (28.1%) | 0.406 / 0.688 / 0.938 | 0.764 |
| Tuned + gate | 67/128 (52.3%) | 64/67 (95.5%) [87.6–98.5%] | 0/32 (0.0%) | 29/96 (30.2%) | 0.406 / 0.656 / 0.938 | 0.765 |
| B0 | 74/128 (57.8%) | 73/74 (98.6%) [92.7–99.8%] | 1/32 (3.1%) | 23/96 (24.0%) | 0.563 / 0.750 / 0.969 | 0.849 |
| B0 + gate | 71/128 (55.5%) | 70/71 (98.6%) [92.4–99.8%] | 1/32 (3.1%) | 26/96 (27.1%) | 0.563 / 0.750 / 0.875 | 0.832 |

### Unrelated and damaged photos

| Run | False accepts [95% CI] | Rejected |
|---|---|---:|
| Original | 92/142 (64.8%) [56.6–72.2%] | 50 |
| Original + gate | 0/142 (0.0%) [0.0–2.6%] | 142 |
| PV control | 0/142 (0.0%) [0.0–2.6%] | 142 |
| Mixed | 3/142 (2.1%) [0.7–6.0%] | 139 |
| Mixed + gate | 0/142 (0.0%) [0.0–2.6%] | 142 |
| Tuned | 1/142 (0.7%) [0.1–3.9%] | 141 |
| Tuned + gate | 0/142 (0.0%) [0.0–2.6%] | 142 |
| B0 | 0/142 (0.0%) [0.0–2.6%] | 142 |
| B0 + gate | 0/142 (0.0%) [0.0–2.6%] | 142 |

#### False accepts by negative category

| Category | n | Original | Mixed | Tuned | B0 |
|---|---:|---:|---:|---:|---:|
| buildings | 12 | 11 | 0 | 0 | 0 |
| ornamental | 12 | 4 | 0 | 0 | 0 |
| household | 12 | 11 | 0 | 0 | 0 |
| artificial | 11 | 7 | 0 | 0 | 0 |
| other crops | 12 | 8 | 1 | 1 | 0 |
| vehicles | 12 | 11 | 0 | 0 | 0 |
| devices | 12 | 11 | 0 | 0 | 0 |
| screenshots | 12 | 10 | 0 | 0 | 0 |
| landscapes | 11 | 9 | 1 | 0 | 0 |
| animals | 12 | 10 | 1 | 0 | 0 |
| blurred | 12 | 0 | 0 | 0 | 0 |
| corrupt | 12 | 0 | 0 | 0 | 0 |

The PV control and the three MobileNetV3Small gated policies accept zero negatives in these categories. The category table compares flat rules. Every method receives the same quality check. Of 142 inputs, 28 fail before inference. The errors on intact images matter even with perfect detection of the deliberately damaged cases.

## Calibration after transfer

The table uses the full four-way condition distribution on every quality-passing input before abstention. ECE uses ten equal-width bins. NLL uses natural logs. Brier is the sum of squared class errors averaged over photos. Lower is better for each. A domain gate changes which items are accepted without changing a given head’s calibration scores.

| Source | Head | n | ECE before → after | NLL before → after | Brier before → after |
|---|---|---:|---:|---:|---:|
| PV | Original | 128 | 0.046 → 0.024 | 0.145 → 0.128 | 0.075 → 0.070 |
| PV | PV control | 128 | 0.113 → 0.467 | 0.479 → 1.005 | 0.249 → 0.536 |
| PV | Mixed | 128 | 0.076 → 0.069 | 0.523 → 0.520 | 0.284 → 0.284 |
| PV | Tuned | 128 | 0.057 → 0.053 | 0.438 → 0.431 | 0.234 → 0.229 |
| PV | B0 | 128 | 0.094 → 0.053 | 0.349 → 0.322 | 0.174 → 0.164 |
| PlantDoc | Original | 36 | 0.329 → 0.378 | 2.621 → 3.340 | 0.753 → 0.780 |
| PlantDoc | PV control | 36 | 0.199 → 0.138 | 1.366 → 1.268 | 0.736 → 0.693 |
| PlantDoc | Mixed | 36 | 0.328 → 0.377 | 1.885 → 2.204 | 0.893 → 0.960 |
| PlantDoc | Tuned | 36 | 0.337 → 0.394 | 1.925 → 2.212 | 0.901 → 0.959 |
| PlantDoc | B0 | 36 | 0.359 → 0.458 | 1.886 → 2.211 | 0.904 → 0.961 |
| Waykule | Original | 96 | 0.637 → 0.663 | 4.607 → 6.011 | 1.324 → 1.362 |
| Waykule | PV control | 96 | 0.387 → 0.106 | 2.461 → 1.407 | 1.019 → 0.760 |
| Waykule | Mixed | 96 | 0.204 → 0.271 | 1.708 → 1.978 | 0.825 → 0.872 |
| Waykule | Tuned | 96 | 0.320 → 0.380 | 1.890 → 2.183 | 0.887 → 0.938 |
| Waykule | B0 | 96 | 0.369 → 0.392 | 1.937 → 2.243 | 0.947 → 1.007 |
| Negatives | Original | 114 | 0.803 → 0.824 | 12.353 → 15.480 | 1.651 → 1.678 |
| Negatives | PV control | 114 | 0.681 → 0.356 | 6.442 → 2.138 | 1.516 → 1.043 |
| Negatives | Mixed | 114 | 0.053 → 0.044 | 0.285 → 0.278 | 0.147 → 0.142 |
| Negatives | Tuned | 114 | 0.052 → 0.033 | 0.172 → 0.163 | 0.087 → 0.083 |
| Negatives | B0 | 114 | 0.087 → 0.069 | 0.156 → 0.123 | 0.063 → 0.053 |

## External confusion and per-class performance

Each row gives counts predicted as early, late, healthy and withheld, in that order. Precision, recall and F1 follow for the three supported classes. A missing prediction denominator has no defined precision. The last row counts unsupported photos. Rejection may reflect a quality issue, a domain check, a trained unknown output or low confidence.

| Head | Reference | E, L, H, withheld | Precision | Recall | F1 |
|---|---|---|---:|---:|---:|
| Original | Early | 21, 1, 0, 2 | 0.296 | 0.875 | 0.442 |
| Original | Late | 22, 1, 0, 1 | 0.100 | 0.042 | 0.059 |
| Original | Healthy | 11, 5, 0, 8 | — | 0.000 | 0.000 |
| Original | Other | 17, 3, 0, 4 | — | — | — |
| Original + gate | Early | 4, 0, 0, 20 | 0.500 | 0.167 | 0.250 |
| Original + gate | Late | 1, 0, 0, 23 | — | 0.000 | 0.000 |
| Original + gate | Healthy | 1, 0, 0, 23 | — | 0.000 | 0.000 |
| Original + gate | Other | 2, 0, 0, 22 | — | — | — |
| Mixed | Early | 3, 4, 3, 14 | 0.600 | 0.125 | 0.207 |
| Mixed | Late | 1, 4, 3, 16 | 0.400 | 0.167 | 0.235 |
| Mixed | Healthy | 0, 1, 7, 16 | 0.500 | 0.292 | 0.368 |
| Mixed | Other | 1, 1, 1, 21 | — | — | — |
| Mixed + gate | Early | 1, 0, 1, 22 | 1.000 | 0.042 | 0.080 |
| Mixed + gate | Late | 0, 0, 0, 24 | — | 0.000 | 0.000 |
| Mixed + gate | Healthy | 0, 0, 1, 23 | 0.500 | 0.042 | 0.077 |
| Mixed + gate | Other | 0, 0, 0, 24 | — | — | — |
| Tuned | Early | 3, 4, 2, 15 | 0.600 | 0.125 | 0.207 |
| Tuned | Late | 1, 1, 3, 19 | 0.143 | 0.042 | 0.065 |
| Tuned | Healthy | 0, 1, 4, 19 | 0.400 | 0.167 | 0.235 |
| Tuned | Other | 1, 1, 1, 21 | — | — | — |
| Tuned + gate | Early | 1, 0, 2, 21 | 1.000 | 0.042 | 0.080 |
| Tuned + gate | Late | 0, 0, 0, 24 | — | 0.000 | 0.000 |
| Tuned + gate | Healthy | 0, 0, 0, 24 | 0.000 | 0.000 | 0.000 |
| Tuned + gate | Other | 0, 0, 0, 24 | — | — | — |
| B0 | Early | 2, 7, 1, 14 | 0.143 | 0.083 | 0.105 |
| B0 | Late | 6, 5, 2, 11 | 0.385 | 0.208 | 0.270 |
| B0 | Healthy | 1, 1, 7, 15 | 0.538 | 0.292 | 0.378 |
| B0 | Other | 5, 0, 3, 16 | — | — | — |
| B0 + gate | Early | 0, 4, 0, 20 | 0.000 | 0.000 | 0.000 |
| B0 + gate | Late | 3, 1, 0, 20 | 0.167 | 0.042 | 0.067 |
| B0 + gate | Healthy | 1, 1, 2, 20 | 0.667 | 0.083 | 0.148 |
| B0 + gate | Other | 2, 0, 1, 21 | — | — | — |

## CPU deployment costs

Windows laptop CPU, single-image ONNX Runtime 1.23.2. Each fresh process measures bundle verification, load and first inference, followed by 30 warm calls across the external photos. Each call includes the input hash, decode, preprocessing, quality check, both heads and decision. Peak RSS samples the entire Python process at 20 ms intervals. Timing and page residency vary with load. These measurements exclude imports, Streamlit and any network transfer.

| Graph | Bytes | Threads | Load + first, ms | Median, ms | p95, ms | Peak RSS, MiB |
|---|---:|---:|---:|---:|---:|---:|
| MobileNetV3Small mixed | 3768963 | 1 | 1871.57 | 30.13 | 41.70 | 70.94 |
| MobileNetV3Small mixed | 3768963 | 2 | 455.60 | 26.37 | 30.00 | 71.86 |
| MobileNetV3Small tuned | 3789024 | 1 | 510.65 | 27.91 | 31.64 | 71.86 |
| MobileNetV3Small tuned | 3789024 | 2 | 448.12 | 34.99 | 55.76 | 72.27 |
| EfficientNetB0 mixed | 16094198 | 1 | 1408.63 | 140.28 | 191.41 | 103.01 |
| EfficientNetB0 mixed | 16094198 | 2 | 941.15 | 83.63 | 99.79 | 103.58 |

Parity checks on 12 calibration images per export passed. Maximum absolute logit differences between Keras and FP32 ONNX were 0.00001192 for the control, 0.00001502 for mixed 0.00002289 for tuned and 0.00001025 for EfficientNetB0. The seven-logit research contract cannot be loaded through the release registry. This checks implementation agreement only.

## Unseen species development test

Run `158740c140978cadcda5` · split `d2d79aa8950220cc4412afa8ee7389298029fbcb2450de52ec20d84d49925d82`. A clean acquisition rechecked all 96 public occurrence records, photo licenses and image digests and reproduced the cached split. One named recorder group per example. Train / validation / calibration / development test 49/11/11/25. Preserve the underlying local attribution ledger. The 11 *Hemidactylus frenatus* examples were excluded from this fit. *Calotes versicolor* supplied the negative training class. All observations were seen in earlier development.

| True species | Raw predictions | After rejection | Target recall after rejection |
|---|---|---|---:|
| Psammophilus dorsalis | 3, 2, 2 | 1, 0, 6 | 1/7 |
| Eutropis carinata | 0, 6, 1 | 0, 3, 4 | 3/7 |
| Hemidactylus frenatus | 2, 7, 2 | 0, 2, 9 | Unsupported |

Prediction columns are the two trained targets in row order and other or withheld. Raw accuracy 11/25, raw three-class macro F1 0.432, selective three-class macro F1 0.450. Accepted 6/25 with 4/6 correct, false acceptance 2/11 and false rejection 10/14. Temperature 0.219. Calibration negative log likelihood fell from 1.017 to 0.913 on the calibration partition. No region was independently reserved. This study supports neither broad species identification nor any safety claim.

## Next decision

Acquire a separately reviewed field validation and calibration source with clear plant IDs before choosing another operating point. Reserve a different farm and region for both blights, healthy controls and unsupported stresses. Preserve the original FP32 result for comparison. No tuning on this report can turn these same photos into an independent test. The health notebooks reproduce the existing [oral view and skin pilots](ML_RESULTS.md). No new disease model or patient result was generated.

## T4 comparison · 18 December 2026

The owner reported these Colab validation macro F1 values for the same compact field study. They are separate from the laptop runs. No replay of the training job was requested or performed.

| Encoder | Frozen | Fine-tuned |
|---|---:|---:|
| MobileNetV3Small | 0.898161 | 0.903208 |
| EfficientNetB0 | 0.915798 | 0.914371 |
| EfficientNetV2B0 | 0.856355 | 0.881294 |

Frozen EfficientNetB0 won on validation. Both FP32 exports passed numerical comparison in the observed session. No independent scoring. The saved mixed evaluation JSON in Drive agrees with the owner's external and unrelated results. The six validation scores above are user-provided. Full file integrity can be checked on an authorized local copy with `python -m training.t4_audit PATH_TO_STAGED`. This command reads summaries and verifies local graph, label and report hashes without running a model.

| External policy | Correct / accepted | Coverage | Valid rejected | Unsupported accepted | Recall early / late / healthy | Supported macro F1 |
|---|---:|---:|---:|---:|---:|---:|
| Flat | 13/40 | 40/96 | 41/72 | 9/24 | 3/24 (12.5%) / 4/24 (16.67%) / 6/24 (25%) | 0.239340 |
| Hierarchical | 1/13 | 13/96 | 62/72 | 3/24 | 0/24 / 1/24 / 0/24 | 0.022222 |

The flat rule accepted 0/142 unrelated probes. On the 128 controlled examples it answered 72/73 accepted correctly. Validation used raw four-label predictions. The field metric covers three supported labels with abstentions counted as misses. Even on the same selective metric, controlled macro F1 was 0.842124 versus 0.239340 externally. The saved field matrix shows seven swaps in **each** direction between the two blights. A quality veto explains none of the 96 field cases. The plant gate stopped 36 and the crop gate another 35. Temperature scaling reduced controlled ECE10 from 0.07853 to 0.07219 but worsened external ECE10 from 0.33447 to 0.40975 and external NLL from 1.90130 to 2.25622. See [comparison checks](training/t4_audit.py). These are development observations with provisional source labels. They cannot establish causal background reliance or independent accuracy.

## Matched source comparison · 25 December 2026

Reproduce with [the transfer notebook](notebooks/Guardian_AI_Crop_Transfer.ipynb) or [the local study](training/field_transfer.py). This is a small experiment to isolate source effects. It intentionally reduces the controlled arm to the field sample budget. It is unsuitable for ranking against the previous larger T4 comparison.

The earlier training manifest had 35 early, 13 late, 44 healthy and 6 other SLIF groups versus 64 of each label from PlantVillage. There were 126 additional unrelated training examples. Both selection and temperature fitting lacked field positives. The new study reserved **different** SLIF validation and calibration groups, each with 7 early, 3 late, 9 healthy and 1 other. The remaining 58 field inputs have counts 21, 7, 26 and 4. Only the original development training pool was repartitioned. An SLIF filename parent is a proxy for related photographs. This cannot prove separation by farm or plant.

Each arm used those same four counts, frozen MobileNetV3Small features at 160 px, the same seed, class weighting, optimizer, stopping policy and two training views. The mixed arm used 28 field and 30 controlled images. The plain ablation repeated the raw view. The other arms used a second view with mild brightness, contrast, rotation, horizontal reflection and variable framing. Open Images was excluded from the matched arms to keep the budget and sources comparable. This removes negative diversity and can increase false acceptance.

| Waykule arm | Correct / accepted | Coverage | Valid rejected | Unsupported accepted | Recall early / late / healthy | F1 | Unrelated accepted |
|---|---:|---:|---:|---:|---|---:|---:|
| Controlled only | Undefined | 0/96 | 72/72 | 0/24 | 0/24 · 0/24 · 0/24 | 0.0000 | 0/142 |
| Field only | 4/17 | 17/96 | 58/72 | 3/24 | 4/24 · 0/24 · 0/24 | 0.0650 | 24/142 |
| Mixed | 7/16 | 16/96 | 57/72 | 1/24 | 5/24 · 2/24 · 0/24 | 0.1390 | 45/142 |
| Mixed plain | 8/21 | 21/96 | 54/72 | 3/24 | 7/24 · 1/24 · 0/24 | 0.1376 | 74/142 |

For scale, 95% Wilson intervals for correct answers among accepted images are 20.1–48.0% for the earlier T4 flat result and 23.1–66.8% for the smaller mixed arm. The small mixed arm's valid rejection interval is 68.4–86.9%, its unsupported field acceptance interval is 0.7–20.2% and its unrelated acceptance interval is 24.6–39.7%. Shared devices, plants or farms may make these binomial intervals optimistic. The same field examples recur across arms. Comparing separate intervals cannot establish a paired improvement.

**No nomination.** Each arm abstained on all 20 field validation cases under the uncalibrated decision rule. The selection rule compares the harmonic mean of accepted accuracy, supported coverage, specificity on unsupported examples, macro F1 and the lowest supported recall. Any zero or undefined accepted accuracy blocks selection. Epoch stopping still uses raw macro F1. Calibration occurs after that decision. No probe score can trigger a nomination. The plain arm is a diagnostic ablation only.

- The mixed temperature was 0.1380. The fitted transform increased external ECE10 from 0.0582 to 0.3328. A low raw calibration error did not translate to useful coverage. Just one calibration negative cannot establish rejection behavior. Retain the 0.75 confidence and 0.15 margin settings as research controls only.
- Masking the outer eighth of each edge with mid-gray changed 53/96 mixed top labels and 51/96 plain top labels before rejection. This demonstrates sensitivity to framing. The band can include leaf tissue and the mask itself is artificial. Test real paired backgrounds and lesion-preserving crops before attributing errors to background alone.
- Every fifth row from train, validation, calibration and external matched the common inference preprocessor exactly on this machine (160 checks). This rules out a simple tensor conversion discrepancy on that sample. Different framing, device processing, archived resizing and provisional label definitions remain plausible contributors. The T4 export parity checks test the conversion separately.
- The flat T4 errors and tiny matched study justify new source groups and field-calibrated negative coverage before another GPU search. Keep PlantDoc, Waykule and unrelated outcomes in development. No independent results were read or produced. A new source with adjudicated blight labels and held-out farms remains necessary.

## Replacing 42 controlled negatives · 25 December 2026

[Paired study](training/field_negatives.py) · local result `8fa9b32cd79da96e8a38`. Both MobileNetV3Small heads used frozen 160 px features and the same 314 label positions. Use 85 early, 71 late, 90 healthy and 68 rejection examples, two training views, the previous weights by class, optimizer, seed and stopping rule. Keep 58 SLIF training groups plus the same 20 field validation and 20 calibration groups as the matched study. The control uses all 256 compact PlantVillage training examples. In the diverse arm, replace 42 PlantVillage rejection examples in place with six Open Images examples from each of seven categories. No fit on the other inputs. The validation and calibration feature vectors in the two earlier caches matched exactly. Selection of the stopping epoch uses raw field validation F1. The heads stopped improving at epochs two and five respectively. Compare unscaled logits with temperatures learned on the same small field calibration set. Do not choose between the heads or thresholds from this table.

| Arm on Waykule | Correct / accepted | Coverage | Valid rejected | Unsupported accepted | Early / late / healthy correct out of 24 each | Macro F1 | ECE10 | Unrelated accepted |
|---|---:|---:|---:|---:|---|---:|---:|---:|
| Control, unscaled | 6/17 | 17/96 | 60/72 | 5/24 | 3 / 2 / 1 | 0.13040 | 0.2112 | 41/142 |
| Control, T = 0.759 | 7/23 | 23/96 | 55/72 | 6/24 | 4 / 2 / 1 | 0.13846 | 0.2866 | 60/142 |
| Diverse, unscaled | 1/3 | 3/96 | 69/72 | 0/24 | 0 / 1 / 0 | 0.02469 | 0.3937 | 1/142 |
| Diverse, T = 0.575 | 2/7 | 7/96 | 65/72 | 0/24 | 1 / 1 / 0 | 0.05048 | 0.5252 | 3/142 |

Diverse training substantially reduced unrelated acceptance. It also withheld more valid field examples and lost every healthy field case. The scaled diverse model reached 0.7296 on field validation, 0.7737 on the controlled development comparison and 0.0505 on Waykule. On PlantDoc it got 2/8 accepted correct. Both temperatures improved calibration-set negative log likelihood while worsening external calibration error. Even a small field validation sample can reward a narrow collection style. Further threshold changes alone are poorly justified. Retain both experiments as development evidence only. Assam, OLID I and all other reserves were excluded.

Reproduce locally with `python -m training.field_negatives` in the original laptop research environment. This analysis depends on pinned local feature snapshots from the field and transfer experiments. It stops if hashes or groups differ. No new GPU run or inference export is necessary.

## Detecting the collection from image colors

Can a simple rule distinguish controlled and field photos without learning disease labels? The [source probe](training/source_probe.py) used only six features per image region, the mean and standard deviation of each RGB channel. The outer 16-pixel band and the central 96 × 96 square of a 160 × 160 image each supply 9,216 pixels. Each region has its own nearest-centroid rule standardized on the same 54 training pairs of PlantVillage and SLIF photos. Match 21 early, seven late and 26 healthy pairs. No image from calibration or a reserve is used.

| Balanced source test | Matched pairs | Border correct | Center correct |
|---|---:|---:|---:|
| PlantVillage vs SLIF validation | 19 | 29/38 (76.32%) | 30/38 (78.95%) |
| PlantVillage vs Waykule development | 72 | 133/144 (92.36%) | 117/144 (81.25%) |
| PlantVillage vs PlantDoc development | 24 | 42/48 (87.50%) | 38/48 (79.17%) |

These are **source identification** results. The last two rows reuse some of the same controlled photos. The two domains are matched within each tomato label. PlantDoc contributes no verified healthy cases. Strong source cues remain in both regions. The border may contain leaf tissue and the center may contain background. Camera, framing, cultivar and illumination also differ. This experiment cannot establish which cue a condition model uses. Before a new crop fit, obtain separate development photos of the same leaf under different backgrounds and hold out entire plant groups. Keep the Assam collection outside this work.

## India-only design decision · 25 December 2026

The owner-reported frozen EfficientNetB0 validation F1 of 0.915798 and external 0.239340 with 13/40 correct accepted and 41/72 supported rejected remain historical. Controlled and external scores need not use identical denominators. The source and negative experiments above support testing for dataset shortcuts and over-rejection. They do not isolate a causal effect of background, preprocessing or threshold. No new training or scoring was performed.

[Matched-arm preparation](training/india_crop.py) now fixes training class counts and shared field negatives across controlled, field and mixed supported examples. It excludes locked rows, uses plant and near-copy families and checks field-only validation and calibration. Only synthetic fixtures have passed. No reviewed India plan exists. Both Barak Valley releases remain excluded. See the [protocol](INDIA_MODEL_ROADMAP.md) for the planned controls.

## New source review

The [ICVDD timing analysis](INDIA_DATASET_RESEARCH.md#indian-tomato-observations-and-capture-time-audit) found that one filename-based block would hold 80 of 147 tomato entries at a 30-second adjacency threshold. This justifies checking session and observer provenance before any split. Nine additional GBIF tomato observations passed basic file checks but have no disease or verified farm labels. No training arm has been selected and no new field model result exists.

The [completed ICVDD audit](INDIA_DATASET_RESEARCH.md#icvdd-archive-verified--25-december-2026) links all 147 tomato entries. No exact pixel or dHash matches were found among them. All reported the same phone model and no GPS tags. Late blight is absent. These are collection-quality findings only.

## India training-farm probe · 28 December 2026

Implemented a [source check](training/india_source_probe.py) using the existing six RGB statistics for each region. It matches supported training examples on label, state and camera model, withholding related farms from every fitted comparison. Unknowns, validation, calibration and independent photos are never opened. The first synthetic fixture changed brightness alone and one central projection differed from the expected result. The corrected fixture deliberately separates both mean and contrast. The production projection rule is unchanged. No Indian capture effect or disease result has been measured.

The [Rajasthan archive review](INDIA_DATASET_RESEARCH.md#rajasthan-field-benchmark) found 92 training frames with late blight, eight with only that annotation and zero training instances for early blight or healthy. Of 201 pairs of adjacent filenames within two seconds, 87 crossed published partitions. Times cannot prove group overlap. Even with distinct training hashes, using this as a stand-alone three-class dataset would leave two unsupported labels. No model was run. Seek plant-level diagnoses and farm, capture session and parent links for all three classes across independent sites.

## Rajasthan annotation scale · 29 December 2026

The [training annotation audit](training/india_tomato_geometry.py) uses only the [pinned noncommercial release and required credits](INDIA_DATASET_RESEARCH.md#rajasthan-field-benchmark). No image, validation or test annotation files are opened inside the ZIP. No model is fitted or scored. All 1,244 training image declarations were square at 640 px. One extra leaf-miner annotation exactly repeated its class and rectangle in the same frame. Only this summary deduplicates it. The publisher archive is unchanged.

There were 354 distinct late-blight rectangles in 92 frames. Of these frames, 84 had more than one annotated condition. In 46, at least one late-blight box intersected a different condition with positive area. In the remaining 38 mixed frames the rectangles did not intersect. Of the 354 late-blight boxes, 69 intersected another class. Leaf miner intersected 59 and magnesium deficiency intersected 12. A box can intersect both. A rectangle includes context and can overlap another without the symptoms actually coinciding.

The table projects the shorter rectangle side under uniform square resizing. For source width 640, multiply the shorter side by the target width and divide by 640. Count lengths strictly below the stated cutoffs before rounding. Four and eight pixels are descriptive size bands with no validated meaning for disease recognition.

| Input side | Boxes below 4 px | Boxes below 8 px | Frames with any box below 8 px | Frames with every box below 8 px |
|---:|---:|---:|---:|---:|
| 160 | 5 | 87 | 49 | 17 |
| 192 | 3 | 55 | 31 | 8 |
| 224 | 0 | 36 | 24 | 5 |
| 320 | 0 | 5 | 5 | 1 |

Small markings may lose detail at 160 px. This does not explain the prior external F1 by itself. The prior classifier and these detection annotations come from different studies. A 224 px input has 1.96 times the pixel count of 160 px. Measure actual CPU latency and peak memory before considering a change. No threshold, image transform or deployed input has changed.

## Paired comparison readiness · 29 December 2026

The standalone [paired comparison](training/india_crop_pair.py) returned `ready=false` before accessing a development package. There is no approved field cohort. No new training or measured field accuracy. The [source review](INDIA_DATASET_RESEARCH.md#tomato-field-catalogue-follow-up--29-december-2026) added no eligible images. Preserve the earlier external macro F1 and the [synthetic CPU results](ML_RESULTS.md#synthetic-cpu-sizing--29-december-2026) as distinct forms of evidence.

## Paired study robustness check

A synthetic fixture with six early-blight views across three plants on two farms produced opposite comparisons. At 160 pixels four views of the same plant were correct. At 224 pixels only the other farm's sole plant was correct. Photo-weighted recall fell from 4/6 to 1/6, while equal-plant and equal-farm recall rose from 1/4 to 1/2. Dropping one farm reversed the comparison. The test verifies [how the report handles sampling imbalance](ML_GUIDE.md#farm-sensitivity-in-paired-tomato-reports). These are constructed decisions, with no trained model or measured Indian performance.

## Indian source quality checks · 29 December 2026

[Archived photos](INDIA_DATASET_RESEARCH.md#verified-indian-tomato-archives--29-december-2026) show why the next study needs source-aware review. All 188 JPEGs met the basic quality thresholds at both sizes. In Sikkim the long-to-short side ratio reached 1.5 on 5/14 early-blight entries, 0/17 late-blight entries and 0/10 healthy entries. The current square resize would distort elongated frames more. The difference could reflect capture, editing or chance. Inspect the original capture protocol and compare aspect-preserving preprocessing on future approved validation farms. Do not infer disease from shape, tune on these folders or attribute the historical generalization gap to this observation.

## Tomato framing and farm sampling · 30 December 2026

The [input audit](training/india_crop_framing.py) used only the 82 tomato JPEGs from [Chettri et al., Sikkim v3](https://doi.org/10.17632/4wz7zbk635.3), CC BY 4.0. The local, in-memory audit applies EXIF orientation, measures the current square stretch and compares it with bilinear resizing to fit the whole frame with neutral grey padding. No image or per-file measurement was retained by the tool. The second Python environment reproduced all aggregates.

| Whole-frame measurement | 160 px | 224 px |
|---|---:|---:|
| Minimum short edge of actual content | 91 px | 127 px |
| Median short edge of actual content | 137 px | 192 px |
| Frames with fewer than 128 content pixels on the short edge | 26 | 1 |
| Median padded area | 14.38% | 14.29% |
| Brightness and contrast passes, stretched / content / padded | 82 / 82 / 82 | 82 / 82 / 82 |

The 128-pixel reference is descriptive. It has no role in rejection. Direct stretch changes relative axis scales by a median 1.17× and up to 1.76×. A centred square cut would discard a median 14.4% of source area. At least a quarter is lost in 19 frames and at least a third in eight, including five of the 14 early-blight folder entries. Area loss alone does not reveal whether the lost area contains a lesion. Padding can create artificial contrast, as the flat-colour test demonstrates. Check photo content separately from any padding in a future transform study. Input geometry cannot establish a preferable classifier.

**Synthetic sampling experiment.** In each of 1,000 trials, take four plants from 16 candidate plants on three farms with 12, 3 and 1 plants. Set each synthetic SHA to `split_hash([trial, farm, plant])` with zero-based indices. Compare sorting by `split_hash(["india-tomato-01", sha])` with [farm interleaving](training/india_crop.py). Both Python versions reproduced the results.

| Farms represented | Original ordering | Interleaved |
|---|---:|---:|
| One | 280 | 0 |
| Two | 598 | 0 |
| Three | 122 | 1,000 |

The original one-farm subsets would have caused preflight to abort. Interleaving improves site coverage in this fixture. It cannot make an inadequate collection representative. No real cohort was fitted or scored.

## Sparse tomato farm partitions · 30 December 2026

I compared the original random assignment at `a68b71c` with the [whole-group search](training/india_partition.py) on a [synthetic fixture](tests/test_india_partition.py). For each farm count, vary the hashed identifiers with trial indices 0 through 23. Give each of the four labels its own field farms with one plant per site. Two additional controlled sites each provide one plant per supported condition. Keep the synthetic reserve separate. Count a success only when proposal, audit and all three matched study arms succeed with a temporary test pin.

| Field farms per label | Earlier successful layouts / 24 | Revised successful layouts / 24 |
|---|---:|---:|
| 6 | 0 | 24 |
| 7 | 0 | 24 |
| 8 | 7 | 24 |
| 10 | 18 | 24 |

The old process failed to propose an assignment in 70 cases. One more assignment failed during study arm matching. Both Python versions reproduced 25/96 versus 96/96. This measures the ability to find structurally feasible layouts. It says nothing about tomato classification accuracy. The new search is bounded and can still miss a solution. If it fails, review the linked groups without subdividing any of them.

All these synthetic field farms were exclusive to one label. The new overlap report exposed that limitation even though each role included all four labels from one state. A real experiment needs review of how condition, site, capture setting and device interact. The three other domains retained identical assignments on their existing synthetic fixtures.

## Tomato photo overlap and camera checks · 1 January 2027

A synthetic development original reflected into validation, rotated into calibration or flipped against a catalogue-only reserve fingerprint passed the previous split audit. The new [development verifier](training/india_policy.py) groups direct and orientation hashes transitively at the existing four-bit dHash distance. The protected side contributes only its existing anonymous fingerprints. It opens no reserve imagery. Review any cross-partition match or conflict in plant, farm, label or capture setting before a new pin.

In a separate local check, 64 seeded synthetic RGB textures (seeds 2026–2089, 25 × 18 samples enlarged to 344 × 260, JPEG quality 95) each had three transformed copies resized to 236 × 174 and encoded at quality 79. Direct hashes flagged 0/64 mirrors, 0/64 quarter turns and 0/64 half turns. Including orientation hashes flagged 64/64 of each. Neither method flagged any of the 63 consecutive pairs of distinct synthetic originals. These fixtures say little about crops, heavy edits, different viewpoints or real false matches.

Ran `python -m training.india_crop_copies` on the verified [Sikkim](https://doi.org/10.17632/4wz7zbk635.3) tomato archive and [KhetLeaf](INDIA_DATASET_RESEARCH.md#khetleaf-v10) publisher training files. Only aggregate counts were retained.

| Source | Files checked | Direct candidate families | With orientations | Files in expanded families |
|---|---:|---:|---:|---:|
| Sikkim tomato | 82 | 0 | 0 | 0 |
| KhetLeaf non-tomato | 2,023 | 2 | 5 | 10 |

All five pairs were confined to one folder each. No pair crossed sources. Similar hashes are review prompts. They cannot establish a common plant or certify independence. No labels, groups, training eligibility or holdouts changed.

## Sikkim camera stress check · 1 January 2027

The [paired diagnostic](training/india_crop_focus.py) compared 82 original tomato photos from [Chettri, Yumlembam, Sen and Ghosal](https://doi.org/10.17632/4wz7zbk635.3), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Processing was local and in memory only. After orientation and thumbnailing to at most 800 pixels, the control and three altered conditions used JPEG quality 80. The changes were Gaussian blur with radius 1/80 of the short side, horizontal averaging with radius about 1/40 and downsampling to 48 pixels on the long side followed by bilinear enlargement.

All 82 originals, all controls and every altered version passed the runtime size, brightness and contrast checks at both resolutions. Additional flags from the historical focus heuristic (Laplacian variance below 12) were as follows.

| Input | Originals | JPEG control | Gaussian | Horizontal | Enlarged |
|---|---:|---:|---:|---:|---:|
| 160 | 0 | 0 | 70 | 13 | 73 |
| 224 | 0 | 0 | 82 | 18 | 82 |

The heuristic missed most directional smears. These paired transformations cannot measure field sensitivity or indicate which originals are truly sharp. No change to runtime thresholds. No disease predictions in the stress check.

## Public crop prototype checks · 2 January 2027

The [external report](CROP_REAL_WORLD_TEST_REPORT.md) concerns an educational provider workflow separate from the supervised field benchmarks. The 74 crop photos include Gujarat, Maharashtra and the Maharashtra–Karnataka border. None qualifies as a new protected reserve. No opening of locked tests or change to any historical result.
