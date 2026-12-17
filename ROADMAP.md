# Guardian.AI demonstration plan · proposed for review

## 17 December · branding branch status

Implemented the Streamlit redesign, local-only default, privacy exclusions, image property checks and educational chat. Classification is withheld. Photo hints are provisional. The items below describe the original plan, including completed portions. Remaining targets include reviewed bilingual content, model manifests, evaluation and clean offline packaging.

## 17–19 December · protect the baseline

1. After review, reconcile the existing Main.py changes by hand on a branch from develop. Add secret, environment, upload and dataset exclusions first. Preserve branding, upload, camera and module navigation. Update README claims when behavior changes.
2. Disable external providers and remote assets. Remove active legacy predictions and scores. Show separate unavailable, retake, unsupported, uncertain and accepted states with actionable English and Hindi text. Keep educational pages accessible. Test all four modules with synthetic uploads, missing assets and invalid outputs. A rejected scan must have no condition, risk or stale report.
3. Introduce a versioned model manifest with domain, allowed use, file and ordered-label hashes, preprocessing, dimensions, layout, dtype, output semantics, calibration, evaluation reference and release status. Only explicitly approved bundles load. Reject swapped labels, mismatched shapes, invalid sums, NaNs and ties. Pin tested Windows runtime dependencies separately from training tools.

## 20–24 December · crop feasibility and offline chat

- Candidate scope is tomato leaf early blight, late blight and healthy only if rights and sample counts permit. [PlantVillage](https://huggingface.co/datasets/mohanty/PlantVillage) lists CC BY-SA 3.0 and provides [leaf grouping](https://huggingface.co/datasets/mohanty/PlantVillage/tree/main/leaf_grouping). Record revision, authors, license copy, modifications and attribution. Resolve share-alike implications before distributing derived material. Controlled backgrounds can bias results. Seek independently licensed field photos with reviewed labels and separate collection sites. Without them restrict claims to the benchmark.
- Inventory sources, hashes, class counts and exclusions. Group same leaf, plant, session, duplicates and near duplicates before stratifying train, validation and locked test sets. Audit cross-split matches and per-class support. Quarantine unresolved groups. Keep augmentation and imbalance weighting in training only. Exclude the same images in other color variants.
- Build notebooks for manifest creation, training/resume and evaluation/export. Pin packages and seeds, record environment and split hashes. Use [MobileNetV3Small](https://keras.io/api/applications/mobilenet/mobilenet_models/) pretrained features after weight rights review. Compare 160 and 224 RGB inputs. Apply embedded rescaling once to 0–255 pixels. Freeze backbone, train head, then selectively fine-tune at low learning rate. Compare weighted loss against baseline with validation macro F1. Limit color jitter to preserve lesions.
- Use [free Colab](https://research.google.com/colaboratory/faq.html) when available. Persist latest full model, optimizer, epoch, scheduler state, seeds and best validation checkpoint outside ephemeral runtime. Verify a forced reconnect and reject mismatched manifests. If compute is unavailable, test pipeline with synthetic fixtures and prioritize chat. No paid retry.
- In parallel build small versioned FAQ records with domain, language, reviewed answer, citations, review date and aliases. Rank by local keyword overlap, test Hindi variants and ask for clarification on ambiguity. Abstain outside coverage. Carry only current scan status and accepted label in memory. Test clear, image change, module change and reruns.

## 25–28 December · evidence and performance

- Decode locally with byte and pixel limits, EXIF orientation and RGB normalization. Reject corrupt, blurred, dark and overexposed samples using validation-tuned checks. Evaluate a separate leaf/domain gate against unrelated objects, other plants and unseen diseases. Calibrate class thresholds and top-two margin on validation only. High softmax alone is insufficient.
- Before opening test data agree minimum class recall, maximum wrong-domain acceptance and required coverage with reviewers. Report accuracy, per-class precision, recall, F1, macro F1, support, confusion matrix including rejects, coverage, accepted-only error and out-of-domain false acceptance with sample counts. Separate field and controlled results. No tuning on final test. Failure or inadequate evidence keeps the scanner unavailable for general use.
- Verify exported logits and decisions against source on fixed fixtures. Benchmark [ONNX Runtime](https://onnxruntime.ai/docs/get-started/with-mobile.html) CPU, batch one and one active model. Compare one and two threads. Test [static INT8](https://onnxruntime.ai/docs/performance/model-optimizations/quantization.html) with representative training-only calibration inputs. Rerun evaluation after compression. Record file size, cold start, peak process RAM, median and p95 end-to-end latency over 30 warm runs. Proposed targets are under 3 seconds warm p95 and 1 GB process RAM. Publish measured values only.
- Repeat fixtures connected and disconnected with missing credentials, simulated quota errors and outages. Assert identical decisions, zero external requests, no paid retries and no retained images on disk. Test local startup without network, camera denial, keyboard navigation, narrow screens and Devanagari rendering.

## 29–31 December · release rehearsal

Freeze scope. Package local wheels, approved artifacts, checksums, license notices, installation and rollback instructions. Rehearse a clean offline install and an accepted example only if supported, plus wrong-domain rejection, missing model, bilingual chat and clear session. Publish no service. If training slips, demonstrate the working offline assistant, image checks and honest unavailable states. Include model cards and a test log listing gaps.

## After the demonstration

- Skin candidate [PAD-UFES-20](https://data.mendeley.com/datasets/zr7vgbcyr2/1), CC BY 4.0, smartphone lesion imagery. Audit patient groups, label confirmation, skin tone and device representation. Rebuild taxonomy from source.
- Oral candidate [annotated oral cavity images](https://zenodo.org/records/10664056). License, consent, patient IDs and reference diagnoses remain unverified. Exclude until resolved. Require independent patient-level testing and qualified clinical review for both health modules.
- [SnakeCLEF](https://www.imageclef.org/SnakeCLEF2021) covers snakes only and has severe class imbalance. Verify each image's reuse terms, group observations by observer and location, validate regional species with experts and reject unknown taxa. Never infer handling safety or venom status.
- Review separate commercial and redistribution rights for every source and weight release. Prototype Android only after parity tests on the shared manifest and golden inputs.
