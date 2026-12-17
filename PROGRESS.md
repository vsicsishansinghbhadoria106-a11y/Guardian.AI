# Progress · 17 December 2026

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

The latest complete local suite passed 33 tests, with zero skips. It covers real CPU graph execution, input and label contracts, file tampering, calibration, rejection, split leakage, interrupted optimizer recovery, generated notebook correspondence, clinical data handling, wildlife rights, conversation context and scanner navigation. Local research dependencies passed pip check. Verified all five retained crop and wildlife research exports. A changed test partition is rejected.

Earlier runs exposed missing local dependencies, a Python path leak in the notebook preflight, incomplete wildlife observer coverage and a source photo outside the pixel limit. Added isolated dependencies, cleaned subprocess paths, pooled eligible wildlife negatives and counted excluded oversized images. Reran affected checks. TensorFlow emitted upstream deprecation messages and a warning about using default pretrained weights at 160 px. Real Colab GPU/reconnect behavior, physical camera capture, a clean offline installation, independent expert validation and full-app memory remain unverified.

Next, follow the [roadmap](ROADMAP.md) to improve crop domain rejection and obtain fresh permitted field data. Keep all releases closed and work on focused development branches.
