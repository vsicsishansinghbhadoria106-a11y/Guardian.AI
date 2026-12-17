# Guardian.AI · Engineering roadmap

Target 31 December 2026 · ₹0 · Local educational demo · Last reviewed 17 December

[Measured results](ML_RESULTS.md) · [Dataset research](DATASET_RESEARCH.md) · [Training guide](ML_GUIDE.md) · [Status](PROGRESS.md)

The approved offline architecture is in development. The branding milestone is integrated into develop. Keep the interface frozen until the owner explicitly authorizes visual work. Dates below are review checkpoints. Start work when its dependencies are ready.

## Current baseline

- Five modules available. Four scanners check photos only. No approved classifiers, remote providers or risk estimates. Bilingual retrieval and text-only photo follow-up run locally.
- Verified manifest contract, CPU graph checks, trained reject label, temperature calibration, held-out evaluation, candidate verification and benchmarks. No candidate earns release automatically.
- Controlled crop performance did not carry over to the independent source. The baseline accepted 81/96 unrelated photos. A second gate suppressed these errors but accepted just one supported field example. The measured full crop FP32 model remains a research baseline. Skin and wildlife coverage is inadequate. Oral work tests only the camera view.

## Through 20 December · address the largest failure

1. Prioritize a separate crop domain check. Assemble new permitted negatives including people-free scenes, household objects, screens, unrelated crops, damaged leaves, soil and mixed plant views. Keep training sources separate from all current probes. Document every media licence and upload no identifying material.
2. Obtain expert-reviewed tomato field photos with farm, session, plant, device and region groups. Confirm the rights and parent-image mapping of the proposed Indian and South Asian sources before use. Reserve one untouched location plus unrelated categories. Resolve class definitions, including true healthy vs an unlabeled leaf, before evaluation.
3. Freeze acceptable per-class recall, coverage, false acceptance and latency criteria with the intended reviewers before opening a new holdout. Use grouped validation to compare a dedicated domain model and feature-based rejection. Keep an explicit unknown output. Track both error and abstention. Do not tune on PlantDoc or the wildlife sample.

## Through 24 December · training and assistant quality

- Reproduce the full three-backbone comparison on a free runtime if available. Compare 160 and 224 px and unweighted vs weighted heads. Try limited fine tuning only with independent field validation. Stress-test a real runtime disconnect. Recheck split hashes and consistency of all export outputs.
- For oral research, test genuinely unrelated inputs and broaden the framing study. Disease tasks require de-identified grouped, clinically reviewed endpoints and an independent cohort. For skin, resolve representation, diagnosis verification, device and subgroup coverage before expanding scope. Keep unsupported conditions separate from any interpretation as benign.
- For reptiles, seek larger attributable samples, independent locations, expert-reviewed confusing species and unseen taxa. Never assess venom, handling safety or emergency risk from a prediction.
- Review Hindi and English entries with fluent domain reviewers. Test unsupported requests, emergency escalation, context deletion, mixed languages and phrasing beyond the current word lists. Keep the assistant local with explicit scope limits.

## Through 28 December · integration and verification

- Require licence, data lineage, independent review, uncertainty and domain rejection evidence for each exact model digest. Verify label order and encoder preprocessing, compressed graph parity and per-class behavior. Keep empty registry entries for unapproved domains. Wire approved outputs to the same path online and offline only after review.
- Benchmark cold start, warm median and p95, memory and app overhead on the target laptop. Check large or malformed images, low light, camera failures, offline install, no external requests, session clearing and missing or modified files. Inspect software and model redistribution rights. Archive evaluation evidence privately.

## 29–31 December · demonstration readiness

Rehearse without internet on the laptop using authorized examples. Document limitations, verified capabilities, reproducible test commands and fallback behavior. A photo check plus vetted educational guidance remains the fallback for any unapproved scanner. No scheduled date authorizes frontend redesign, spending, a merge to main or public deployment.
