# Guardian.AI

## Crop Phase 2 · 2 January 2027

[Decision and results](CROP_PHASE_2_RESULTS.md) on `codex/crop-functional-v1`. The experimental scanner uses local checks, optional multiple Gemini readings on consented public crop photos and a local evidence review. All other modules and releases unchanged. False concerns decreased but both cohorts yielded only one named pest each. No general diagnostic, offline crop naming or new-farm reliability claim. Keep the studies separate and pause after this review.

## Original crop prototype · 2 January 2027

The [crop-only branch](CROP_MODULE_STATUS.md) supersedes the Sikkim-only UI restriction for new photos. The owner authorized crop controls and optional Gemini and confirmed unbilled free access for public crop photos only. Local-first processing, explicit consent, no original classifier release, no paid fallback. Preserve historical studies and the optional gallery. No further module development before owner review. Earlier entries below describe the previous scopes.

ज्ञानेन रक्षणम् — Protection Through Knowledge

[Repository](https://github.com/vsicsishansinghbhadoria106-a11y/Guardian.AI) · Original commit f3ab8d029b109806f0236d387425ea3afa1ec13c

The goal is a credible offline educational demonstration by 31 December 2026 on a Windows 10 laptop with an AMD A4-7210, integrated R3 and 8 GB RAM. Preserve Oral Health Scanner, Skin Disease Scanner, Crop Disease Scanner, Reptile Species Identification and Guardian Chatbot. Future targets include Android and PC. Commercial rights require separate review.

The integrated develop branch uses Streamlit, local SVGs and lightweight CSS. It supports image checks and a keyword-based educational chat. The offline architecture on codex/offline-ml adds a closed model registry, research-only experiments and a structured English/Hindi assistant. Work continues on codex/field-reliability from b6e6d31, with additional Hinglish retrieval, mixed-source training and separate notebooks for all four scanners. The frontend is paused until explicitly authorized. Preserve the current layout and assets. All four classifiers await validation. Original training notebooks, data lineage and validation evidence remain unavailable. See the [historical audit](TECHNICAL_AUDIT.md), [current status](PROGRESS.md) and [roadmap](ROADMAP.md).

## Research boundary

The app has no provider calls or automatic download. Research programs fetch explicitly chosen public sources and weights only when run. The local classifier registry has no approved releases. Synthetic tests and experimental benchmark scores cannot change it. Any future integration must share one local decision path both online and offline.

The [dataset review](DATASET_RESEARCH.md), [training guide](ML_GUIDE.md) and [results](ML_RESULTS.md) describe provenance, leakage checks and the limits of the current work. The first crop experiment compares three frozen backbones. MobileNetV3Small FP32 is the current laptop research choice. Field performance prevents activation. No private uploads, medical records or app history go to Colab. Only explicitly permitted public research benchmarks may be processed in an authorized environment. No disease labels are inferred by the app.

[Field study](FIELD_RESULTS.md) compares the full baseline, matched controls, mixed-source transfer, fine-tuning and domain rejection. Known field examples are rejected too often. Keep all probes used so far as development data. A limited Bangladesh reserve is unscored and lacks blight cases. Keep OPEN_LOCK false. The [current field notebook](ML_GUIDE.md#field-study-on-google-colab) includes the ZIP64 fix. Existing successful runs need no additional patch or retraining. Prioritize reviewed, group-separated Indian field validation and test sources. Do not merge into main or deploy.

## Current evidence · 25 December 2026

The [new studies](ML_GUIDE.md#additional-standalone-studies--25-december-2026) preserve the existing baselines. Frozen EfficientNetB0 won the owner's controlled T4 comparison. The stored field report and the new smaller source comparison both show poor transfer. The low-memory studies use MobileNetV3Small at 160 px. No crop variant qualified for nomination. The 29 OLID I reserve images remain unscored.

The expanded India study rejected every supported reptile. The oral category model accepted only two supported images at the held-out camp. Keep the separate view model for camera research only. [Skin Expanded](notebooks/Guardian_AI_Skin_Expanded.ipynb) is the next new fit, using patient groups outside the earlier pilot. HIBA is reserved with metadata only. [The assistant](ASSISTANT_RESEARCH.md) retrieves four additional lessons locally. All release and external provider paths remain disabled. No interface change is needed.

## Follow-up · 25 December 2026

The [Assam archive](DATASET_RESEARCH.md#real-world-sources--25-december-follow-up) is quarantined. Both releases represent the same photo collection. The new [crop comparisons](FIELD_RESULTS.md) measure the effect of negative sources and how easily colors reveal a collection. Neither authorizes release. Use the [aggregate reviewer](training/decision_review.py) for Skin Expanded, oral category and India reptile reports. The owner is running the pinned Skin Expanded notebook independently. Wait for measured aggregates before recording performance. English, Hindi and Hinglish follow-ups can switch languages offline.

## Current scope · India only

New task-specific inputs must be verified Indian originals with permissions, capture evidence, reviewed labels and disjoint groups. This supersedes historical international experiment recommendations. Generic ImageNet provenance is separate. The owner approved completing the bounded offline chatbot first, then returning to Indian tomato research. Reptiles, skin and oral follow. See the [India status](INDIA_MODEL_ROADMAP.md), [source inventory](INDIA_DATASET_RESEARCH.md) and [acceptance proposals](MODEL_ACCEPTANCE_CRITERIA.md). No training cohort or application release is approved.

## India automation status

Four additional [Run All notebooks](ML_GUIDE.md#run-all-notebooks-for-the-india-track--25-december-2026) use explicit source permissions and deterministic grouped splits. All currently stop at preflight. No clinical cloud run is authorized. The [source ledger](training/india_inventory.json) contains 60 review entries. The 64 wildlife and 9 tomato observations are quality-review material only. New model training and the independent lock remain closed.

The [28 December review](INDIA_DATASET_RESEARCH.md#india-source-review--28-december-2026) identifies DermaCon-IN and the CODE collection site. Both remain on hold. The clinical linkage tests used synthetic records. The restricted Rajasthan archive passed its checksum and annotation audit but lacks verified plant groups and three-class coverage. The capture bias diagnostic has been tested with synthetic training images. No new Indian disease or species classifier was fitted.

The India export pipeline now checks for unused normalization inputs before hashing. The [synthetic laptop measurements](ML_RESULTS.md#synthetic-cpu-sizing--29-december-2026) support testing both 160 and 224 px on future eligible cohorts. No training or release approvals changed.

The owner-approved [chatbot milestone](ASSISTANT_RESEARCH.md) covers seven core topics and 18 lessons with sources, safety checks and multilingual follow-ups on the local laptop. The next engineering priority is the India tomato scanner. Clinical and translation review remains pending.

The [paired tomato study](ML_GUIDE.md#paired-indian-tomato-validation) now has a local development entry point. No reviewed crop job or split exists. Four India notebooks remain readiness checks.

The paired tomato report retains all photo metrics and adds [farm sensitivity](ML_GUIDE.md#farm-sensitivity-in-paired-tomato-reports). A synthetic case demonstrated a reversal from repeated views. No resolution or model was selected.

Two [CC BY crop archives](INDIA_DATASET_RESEARCH.md#verified-indian-tomato-archives--29-december-2026) are verified locally. The 82 Sikkim and 106 Dapoli tomato files are additional source audits, separate from the nine unlabelled GBIF observations. Farm and plant linkage remains unverified. No crop job, held-out evaluation or release authorized.

The [Sikkim timing review](INDIA_DATASET_RESEARCH.md#sikkim-capture-timing-review) found seven close pairs across 14 photos within 30 seconds. A private blank evidence worksheet covers all 82. No farm, session or plant IDs have been inferred.

The [farmer submission review](INDIA_DATASET_RESEARCH.md#farmer-submissions-and-archive-reuse--30-december-2026) isolated 46 tomato IDs associated with Indian registrations. No additional verified photo locations or plant groups resulted.

[Tomato sampling and input checks](FIELD_RESULTS.md#tomato-framing-and-farm-sampling--30-december-2026) now cover farm representation and image distortion. Local paired validation also compares candidates at equal supported coverage. No training, deployment or release switch changed.

The [tomato partition search](training/india_partition.py) now counts field plants and preserves capacity for whole farms. Check class overlap within farms and states before interpreting any future validation score. Approval and release gates remain closed.

The [Gujarat audit](INDIA_DATASET_RESEARCH.md#khetleaf-v10) verified a licensed non-tomato source for quality analysis only. The Kokrajhar field study has no verified standalone image permission. Neither adds eligible training groups.

[Tomato overlap checks](FIELD_RESULTS.md#tomato-photo-overlap-and-camera-checks--1-january-2027) include mirrored and rotated development photographs. Compare the camera-screened final metrics with the model-only baseline. No eligible tomato training package or new independent outcomes.

The [new source checks](INDIA_DATASET_RESEARCH.md#field-source-checks--1-january-2027) found overlapping Assam study counts, seven published GTLD files and a licence discrepancy in the Tamil Nadu export. None provides a confirmed set of independent tomato plants.

Camera retakes are excluded from the calibration fit and counted against final validation coverage. One-per-plant temperatures are diagnostics only. The focus stress test found weak sensitivity to directional movement.

## Current crop scope · 1 January 2027

The owner selected an online dataset with existing reuse rights. No email or permission request is pending for this mode. The [Sikkim comparison](ML_RESULTS.md#sikkim-tomato-comparison--1-january-2027) works offline on 82 exact tomato files. Seven source categories are available only within the demonstration. No new leaf is classified. The production registry and research jobs remain closed. Keep the example files and vectors local.
