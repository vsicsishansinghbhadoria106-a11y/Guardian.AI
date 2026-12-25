# India model acceptance criteria

Proposed pre-evaluation engineering requirements · 25 December 2026

No final protocol has been approved. No final outcomes have been accessed. These numbers are proposed minimum requirements, **not measured performance, clinical standards or guarantees**. An independent reviewer must approve the population, sampling plan, thresholds, stopping rule, subgroup sizes and analysis code before any one-time test. Keep `OPEN_LOCK = False`. Only a separate, reviewed code change can add a release. A missed or unmeasurable requirement means no integration.

## Per-domain proposals

All rates are proportions. Each row applies to a separately versioned model with a frozen mapping. F1 is the unweighted mean over all supported classes. P and R are minima for **each** supported class after withholding uncertain predictions. A rejected positive is a false negative. Healthy, when supported, requires its own evidence.

| Research target | Raw F1 ≥ | Final F1 ≥ | P / R ≥ | Supported coverage ≥ | Accepted accuracy ≥ | False rejection ≤ | Unknown acceptance ≤ | Confident errors ≤ | ECE10 ≤ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Tomato, 3 conditions including healthy | .85 | .80 | .85 / .75 | .80 | .90 | .20 | .05 | .02 | .05 |
| Reptile, each approved species | .90 | .85 | .95 / .80 | .85 | .97 | .15 | .02 | .01 | .04 |
| Skin, clinician-approved targets only | .92 | .88 | .92 / .85 | .90 | .95 | .10 | .02 | .01 | .04 |
| Oral, condition study only | .92 | .88 | .92 / .85 | .90 | .95 | .10 | .02 | .01 | .04 |

| Domain | Minimum new independent units per supported class | Unsupported minimum | Additional review |
|---|---:|---:|---|
| Crop | 200 plants, 10 farms per class | 500 groups | At least three new states. Test outdoor clutter, partial leaves, stages, healthy mimics, other crops, deficiencies and camera tiers. Plant pathologist adjudication. |
| Reptile | 200 distinct observers per species | 600 observation groups | At least three new states where ranges permit. Reviewers check taxonomy, aliases, lookalikes and poorly visible animals. Each priority confused pair needs at least 100 per direction. Wrong confident species calls in each pair must stay ≤ .01. Always keep distance. |
| Skin | 300 patients per condition | 600 patients | Three independent clinics across at least two new states. Dermatologist-defined referral endpoints and skin-tone strata. Report SCC and melanoma separately. |
| Oral | 300 patients per condition | 600 patients | Three independent sites across at least two new states. Dental review by view, tobacco exposure where consented and lesion group. Do not pool view recognition with condition outcomes. |

Clinical review must also predefine a safe referral pathway. For each prespecified urgent group require lower 95% sensitivity bound ≥ .95 for appropriate referral. Require zero false reassuring messages in the safety review. No referral endpoint or expert standard exists in this release. Rejection alone never demonstrates referral success. These are minimum sample requirements. Calculate power again with the expected design effect and expand independent sites before freezing if necessary.

## Denominators and evidence

1. Provide the raw logits confusion matrix on all scored inputs, quality failure counts, and the complete end-to-end matrix on every submitted eligible input. Last column of the final matrix includes explicit unknown, uncertain and failed quality checks. Preserve the separate rejection reasons. Include per-class support, precision, recall, F1, all-class macro and supported-only macro. Missing required groups or undefined metrics fail review.
2. Supported coverage and false rejection divide accepted supported and rejected supported respectively by all supported. Unknown acceptance divides accepted unsupported by all unsupported. Accepted accuracy divides correctly classified supported by **all** accepted, including accepted unsupported. Confident error is wrong accepted at calibrated confidence ≥ .90 divided by all presented. Also tabulate error among high-confidence acceptances and specific harmful confusions. Include matched unknown categories, poor captures, non-target inputs and distinct never-trained species or conditions.
3. Fit temperature only on the designated calibration set. Report raw and calibrated 10-bin equal-width expected calibration error, NLL, multiclass Brier and reliability plots on scored cases before rejection. No risk percentages. Disclose the quality filter denominator. Compare candidate policies at the same coverage during development and freeze a single policy before test.
4. Predeclare state, device tier, lighting, rural or urban site and domain-specific strata. Require at least 100 independent units per reported priority stratum, a maximum .10 deficit in supported recall or coverage versus overall and no breach of the domain unknown-acceptance limit. Insufficient strata mean insufficient evidence. Keep sensitive cells internal and release only approved aggregate statistics.
5. Report counts and two-sided 95% intervals. Use lower bounds for minima and upper bounds for maxima, including subgroup safety limits. Wilson photo intervals in the development utility are descriptive only. For final analysis predefine 10,000 stratified cluster-bootstrap replicates with seed 2026 at the highest independent sampling unit, keeping nested units together. Include independent-unit binomial bounds for rare or zero-event harms. Do not accept a zero-width interval from a zero-event bootstrap. Expand sample sizes if bounds remain inconclusive.

## Offline gate

Proposed per model on the actual AMD A4-7210, 8 GB Windows machine, CPU only. Limit each ONNX to 32 MiB or the stricter runtime limit. Require incremental peak RSS ≤ 512 MiB, median end-to-end ≤ 1.5 s and p95 ≤ 3 s with one active model. Record cold load, 10 warm-ups and 100 measured runs, one and two threads, input resolution and package versions. Include image checks, decoding, preprocessing and decision time. Also report ONNX-only timing. Verify FP32 outputs against the source graph with maximum absolute logit error ≤ 0.001 and no changed final decisions on the parity set. An INT8 candidate requires a separate full check, identical safeguards and no more than .01 supported F1 loss. No device or model has passed these proposed gates.

[Development diagnostics](training/india_evaluation.py) check validation membership, aggregate confusion, sample denominators, state-level results, calibration and candidate file identities. They do not implement a final clinical analysis or open a reserve. The production registry remains empty.
