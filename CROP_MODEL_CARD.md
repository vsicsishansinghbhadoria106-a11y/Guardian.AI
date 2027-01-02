# Guardian.AI · Experimental potato study

**Status — TRAINING REQUIRED.** No Phase 3 specialist is authorized for user predictions.
This card describes a training recipe. See [benchmarks](CROP_SPECIALIST_MODEL_COMPARISON.md)
for already executed comparisons and [field limitations](CROP_REMAINING_LIMITATIONS.md) before use.

## Intended task and exclusions

Test a single known potato host under controlled conditions. The ordered logits are
`early_blight`, `late_blight`, `healthy` and `__unknown__`. A healthy class cannot rule out
infection. The reject class contains only apple scab and tomato early blight. It cannot
represent all unrelated photographs, unseen hosts, mixed infection or abiotic damage.
Do not use outputs to decide on a chemical, nutrient deficiency, dose or crop safety.

## Evidence and provenance

[PlantVillage](https://huggingface.co/datasets/mohanty/PlantVillage) by Mohanty et al.,
CC BY-SA 3.0, revision `9e97599868962bd0079b8db4b7f1efa9185fa1e7`. Preserve attribution
and share-alike obligations. Generic Keras ImageNet initialization has separate provenance
and terms. Neither is India-only. [Singh et al. PLDD-UP](https://doi.org/10.17632/3j4nfkvp2n.1)
is CC BY 4.0 and supplies only a 13-photo post-selection field diagnostic. These images
were used to test other models. They cannot become a new independent release set.

| Split | Early | Late | Healthy | Other | Total |
|---|---:|---:|---:|---:|---:|
| Train | 588 | 548 | 88 | 914 | 2,138 |
| Validation | 124 | 120 | 16 | 189 | 449 |
| Calibration | 124 | 120 | 16 | 184 | 444 |
| Publisher test | 164 | 212 | 32 | 342 | 750 |

One unmapped image was excluded. The prepared 3,781 rows span 896 connected groups.
Leaf IDs, identical decoded pixels and dHash neighbours at distance ≤4 are joined before partitioning.
The split digest is `da0ec7aac2bb0307d3c951d0738e8be331949dc7d4b8d5e00d2939cd5857a600`.
Healthy examples are scarce. Independent farm, plant and session diversity are unverified.

## Model contract and selection

MobileNetV3Small, 160 × 160 RGB bilinear stretch after orientation correction, float32
NHWC [1,160,160,3], raw 0–255, built-in scaling, four logits. Adam head at 0.001 for
up to seven epochs, then up to six at 0.00005 on the last 22 encoder layers excluding
batch normalization. Square-root inverse-frequency weights, dropout 0.2 and mild spatial
augmentation. Seed 1703. Stop after three epochs without lower validation loss, reducing
learning rate after two. Choose lowest validation loss across stages. Exact continuation
of stochastic draws across GPU restarts is not guaranteed.

Fit temperature only on calibration data. Select a confidence and margin pair on that
split by macro F1 including unknown, then lower unknown acceptance and higher known coverage.
Record the full sweep, raw and selective matrices and per-class results. Abstentions share
the last column with explicit unknown in selective scoring. Report coverage separately.
Test CPU ONNX against Keras on up to 12 publisher test cases and three deterministic probes.
Require matching top class and absolute logit error ≤0.001. Keep the export experimental.
Release still requires an independent Indian field study, scope review, measured hardware
limits, agricultural review and explicit approval. See [acceptance policy](MODEL_ACCEPTANCE_CRITERIA.md).
