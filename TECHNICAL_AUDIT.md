# Guardian.AI engineering audit · 17 December 2026

This is a historical assessment of f3ab8d0 and the pre-redesign working file. For the current interface and runtime, see [Progress](PROGRESS.md).

## Scope and reproducibility

GitHub main, origin/main and local main matched f3ab8d0. All 15 tracked files are accounted for. Main.py, README.md, requirements.txt, four HDF5 files, four JSON files, logo, icon, GIF and desktop.ini. No tracked tests, CI, environment lock, training code, data manifests, evaluation reports, ignore rules or standalone license. Verify redistribution rights for branding, weights and source before release. Keep originals intact.

The working Main.py has 92 added and 60 removed lines relative to main. The untracked Streamlit secrets file is outside the snapshot. Its contents were not inspected. Add ignore rules before implementation. Review changes by path. The downloaded brief and ZIP were references. The overlay targets main, would replace local SDK and chat work, still allows remote classification and uses provisional thresholds. Reuse its negative test cases as specifications. Its reported tests do not cover this checkout.

## Checkpoint evidence

Independent read-only h5py inspection, without Keras deserialization or inference. For each model traverse model_weights datasets and compare dictionaries keyed by path with shape, dtype, element count and SHA-256 of raw array bytes. All four dictionaries matched across 314 arrays and 4,052,133 values each. The sorted JSON model_config digest is 942b0714cfccce651e7031ebd343038b59f86f0c88b198daa87c538255753158 for all four. RGB 224×224 input, nested EfficientNetB0, global average pooling, dropout, two-way dense softmax.

| Domain | Labels | Only reachable label indices 0 and 1 | Decision |
|---|---:|---|---|
| Oral | 2 | Oral Cancer (trailing space), normal | Order and task unknown |
| Skin | 9 | actinic keratosis, basal cell carcinoma | 7 unreachable |
| Crop | 44 | Apple___Apple_scab, Apple___Black_rot | 42 unreachable |
| Reptile | 80 | Abaco island boa, Amazon tree boa | 78 unreachable |

All label lists have unique exact strings. Label hashes match reference after CRLF normalization. README and code comments mention 82 reptile classes. Crop, skin and reptile are byte-identical (SHA-256 ea919114ee279e021912abfd097bfe3123d68ce7ab207b6237e05b02df410252). Oral SHA-256 is 569af512be5a7c0fa0bf79b3e53ffe3b294149d57175d6ca395a50aa1e722674. Only oral has the observed Adam iteration counter of 310. This cannot recover epochs, training completion, intended labels, data rights or accuracy. Block all four pending replacements.

## Findings by priority

Line numbers refer to the local working file at review time.

1. **Release blocker** · Lines 600–662 prefer Gemini, then switch classifiers on failure. Missing model can produce risk zero and a report. Missing labels can silently select defaults. The cloud parser defaults missing risk to 50. Local formulas use keywords and confidence, including a 40 + 60 × confidence rule. No calibration or clinical outcome evidence. Remove numeric risk, fallback labels and condition-specific generated advice from the active path.
2. **Release blocker** · Lines 166–171 and 287–308, 625–649. Offline validation accepts input, and either maximum of a valid two-way softmax is at least 0.5. Thresholds 0.45/0.35/0.28/0.22 cannot reject even a tie. Argmax loses ambiguity. The app divides by 255 and the saved configuration contains another 1/255 scale. Training expectations are unknown. Verify a replacement end to end with known pixels.
3. **Privacy** · Analysis, validation, report and chat paths can send images externally, including repeated chat turns. Removing the carried image leaves history. External Google Fonts introduce a network dependency. Bind to loopback, disable telemetry, use system fonts, retain minimal in-memory context and provide a complete clear action. Never render untrusted chat strings through unsafe HTML (118–122).
4. **Dependency drift** · Main uses google-generativeai and gemini-1.5-flash. Local code imports google.genai from google-genai and sets gemini-2.0-flash. The unpinned six-package manifest still lists only the older SDK. A fresh install may fail before offline mode. Google's [lifecycle table](https://ai.google.dev/gemini-api/docs/deprecations) lists 1 June 2026 for 2.0 Flash shutdown. Treat 1.5 as obsolete too. No endpoint tested. [API terms](https://ai.google.dev/gemini-api/terms) require age 18+ and restrict medical uses. Exclude Gemini. No keys needed for the proposed build.
5. **Reliability** · TensorFlow imports at startup and cached model loading precedes Analyze. Multiple models may occupy memory. Relative paths depend on launch directory. Quota flags and reset estimates cannot guarantee provider availability. Broad exceptions obscure failures. Discuss is nested in the transient Analyze branch (669), so a rerun can lose the action. Store results by scanner and image fingerprint, invalidate stale state, and use callbacks. Local keyword chat needs reviewed coverage and bilingual fallbacks. Bound decoded pixels and file size, handle EXIF and multi-frame images explicitly.

## Environment and limits

Windows NT 10.0.19045, four logical processors, about 30.9 GB free on C at inspection. CPU model and memory from owner. Git 2.55.0.windows.5, Python 3.12.4, pip, Node 24.21.0, npm and ripgrep available. Java, gh and CMake not resolved on PATH. Installed Streamlit 1.58.0, TensorFlow 2.20.0, NumPy 2.4.6, Pillow 12.2.0, pillow-heif 1.4.0, h5py 3.14.0, tzdata 2026.2, google-genai 2.9.0, google-generativeai 0.8.6 and pytest 9.1.1. ONNX Runtime absent. pip check passed and both Python sources parsed. Installed metadata does not establish runtime compatibility. No app launch, provider call, model execution, training, clinical validation, offline parity or device profiling in this audit.
