# Reproducible ML research

The approved crop prototype has a separate [runtime guide](CROP_API_SETUP.md). The UI does not import training code or accept research candidates. All directories containing data and models are ignored. Run commands from the repository root. Never load unknown graphs or checkpoints. Use synthetic fixtures in tests.

[Start with Skin Expanded](#additional-standalone-studies--25-december-2026) for the next new fit. The earlier field T4 experiment is complete. Keep its original artifacts.

## Runtime

Install `requirements-ml.txt` in an isolated environment for optional CPU inference. Training requires the separate [training dependencies](training/requirements.txt). The app itself only needs requirements.txt. The checked-in [release map](guardian_ml/runtime.py) has four empty entries and is the trust anchor. No manifest can grant itself permission. Every current call to classify returns unavailable, before opening images, importing the runtime or reading weights.

A future code review must approve an exact semantic version and SHA-256 of manifest.json for one scanner. The layout under models is domain/version/{manifest.json,labels.json,model.onnx,evaluation.json}. Manifest schema 1 includes architecture, dataset revision, license, intended use, split hash, status, model, label and report hashes, image contract, output contract, temperature, decision threshold and top-two margin. Approved evidence must match the graph and split and pass both independent and unknown review. Only then could a separate integration change request a prediction. Never edit a candidate into an approved release by hand.

Images are EXIF-oriented and converted to RGB, stretched with Pillow bilinear resampling, and presented as [1,H,W,3] float32 values in 0–255. The encoder owns scaling. A single CPU session is cached. One output is a finite float32 [1,N] logits tensor. Ordered UTF-8 labels end in a trained __unknown__ class. Use temperature-scaled softmax, reject that class, ties, low scores and narrow margins. The experimental 0.75 and 0.15 thresholds are operating points for measurement only. A single negative class cannot solve open-world recognition. The serving path also withholds small, dark, bright and low-contrast photos. Research metrics below the release gate measure the model decision rule alone, not these retake checks.

## Original training protocol

1. Use the crop notebook or run `python -m training.data data/plantvillage` for verified preparation. Keep data/plantvillage/README.md and [dataset notes](DATASET_RESEARCH.md) with the research. A changed checksum stops preparation. A failed transfer can be restarted by repeating the command.
2. The comparison trains the classification head on frozen ImageNet features for MobileNetV3Small, EfficientNetB0 and EfficientNetV2B0. This original comparison uses frozen encoders throughout. Use the same split and 160 px inputs, train-only horizontal reflection for leaves and inverse-frequency weighting. Compute normalization from training features only and fold it into the Dense layer. Rank by validation macro F1, choosing the smallest within 0.01 of the maximum. The laptop pilot caps examples per class at 64 training, 20 validation, 20 calibration and 32 test. The notebook defaults to all retained images.
3. Feature chunks and atomic head snapshots retain Adam moments, step, best weights, epoch, patience, learning rate and score history. Each epoch has a deterministic shuffle. Resume the same run by keeping the checkpoint root, code and environment unchanged. Changed split, arguments, trainer or recorded library versions produce a different directory. No claim of bitwise equivalence across GPU types.
4. Fit temperature on the calibration partition, compare Keras and FP32 logits and export fixed-shape ONNX. Use only training data to calibrate INT8 convolution and dense operators. Repeat testing for each precision, including the external sample when available. Quantization can lose accuracy or speed. Never select acceptance thresholds or retrain on the locked test.
5. Each candidate contains manifest.json, labels.json, model.onnx and evaluation.json. The FP32 folder also contains reference.keras. Artifacts stay in the private run. Check license conditions before any distribution. Benchmark each candidate in a fresh process with `python -m guardian_ml.benchmark PATH_TO_BUNDLE PATH_TO_TEST_IMAGE --threads 1` and then 2. Use only your own trusted exports. Includes decode, resize, inference and decision, 30 warm runs. Cold timing starts after package imports. Memory is sampled every 20 ms, not a guaranteed high-water mark. Measure app overhead separately.

## Field study on Google Colab

Use the [field notebook in Colab](https://colab.research.google.com/github/vsicsishansinghbhadoria106-a11y/Guardian.AI/blob/29bed33b09c63de5af6bf4f7a303685b4261b884/notebooks/Guardian_AI_Crop_Field.ipynb) or open [the embedded local copy](notebooks/Guardian_AI_Crop_Field.ipynb) via File → Upload notebook. This is a new study. Keep existing checkpoints, the original crop notebook and its outputs. [Dataset inventory](DATASET_RESEARCH.md) · [Measured development results](FIELD_RESULTS.md)

### Plan for a free runtime

- Data downloads are approximately 0.7 GB on a clean runtime, with an extra 0.18 GB only for the independent test. Budget roughly 45 MB for the three ImageNet weight files and 2–5 GB of downloads for a GPU environment. Allow at least 15 GB of temporary disk and 2 GB of free private Drive space. Keep attribution with any permitted use. No personal images or API keys.
- Estimate 45–180 minutes for a first free GPU run including setup, 302 separate photo requests, deduplication, training and CPU export checks. This planning range is unmeasured. Reconnects, rate limits and quota vary. A CPU run deliberately limits itself to the frozen MobileNetV3Small experiment. [Colab resource availability](https://research.google.com/colaboratory/faq.html) is variable. If there is no free accelerator, use CPU or retry another time. Never buy units or enable billing.
- Choose Runtime → Change runtime type → Python 3 and a free T4 GPU if offered. Use Python 3.11–3.13 and standard RAM. Set USE_DRIVE, ALL_BACKBONES and FINE_TUNE to true. Leave OPEN_LOCK false. Review the code before authorizing the optional Drive mount. Only use your own private checkpoint folder.
- Run all cells. Confirm TensorFlow sees a GPU for the full run. The isolated environment uses [pip targeting another Python](https://pip.pypa.io/en/stable/topics/python-option/). The input summary must show 480 train, 108 validation, 108 calibration, 128 controlled, 36 development, 96 external and 142 unrelated. A changed checksum or group allocation stops execution. Never bypass a source access error.
- Save location is MyDrive/Guardian.AI/field-study/staged or frozen, with an experiment ID under it. Checkpoints include feature blocks, head optimizer state, best weights, validation curves and progressive Keras epochs with optimizer state. An epoch interrupted mid-write restarts from the last complete history entry. Dependencies and raw files are reconstructed on a fresh runtime. Rerun all cells with identical settings to resume. Changed code, environment or data may create a new run. USE_DRIVE false is ephemeral.
- Inspect the validation table, curves, per-class metrics, reliability statistics, confusion matrices, separate category errors, parity and CPU timings. Retain private model.onnx, labels.json, manifest.json and evaluation.json together. Nothing is copied to the app. Never publish a reference Keras model, embeddings, photos or Drive data. The earlier T4 session completed with a temporary ZIP64 workaround. The version linked above includes the fix. A full rerun of that revision after a real Drive disconnect remains unverified.
- **Leave the independent test closed.** The last cell is a separate one-time research facility. Record the model hash, thresholds, acceptance criteria and reviewer decision before opening. Its marker and receipt detect a repeat in the same Drive root. They cannot prevent a new session from selecting another directory. A failed start requires review, never delete the marker. OLID I cannot measure blight sensitivity.

### If a field cell stops

- If the earlier session already printed both FP32 exports and the final locked message, keep those results. No retraining is needed for this fix. A blank CPU cell in the older notebook could mean Colab dropped the process output.
- If preparation stopped while reading a ZIP64 directory, open the pinned revision above. Keep the same private Drive folder and training settings. Run all cells in order so the updated embedded modules are written before preparation. Leave out any temporary archive patch. Do not delete a cache or checkpoint to force a match.
- The revised notebook displays the subprocess output before reporting a failure. Check the first error in that cell. Retry transient transfer failures with the same settings. Stop on access, integrity, membership or licence failures. Keep notebook output private. The CPU check prints one JSON report per thread count.

### Local reproduction

Use a separate environment with the pinned training dependencies below. The following starts the new study from public data, without opening the reserve. Run from the repository root. Switch progressive tuning off for a quick frozen-only replay. The laptop comparison used the same fitting and export functions directly under .local/field, with only MobileNetV3Small progressively tuned. Local NumPy version and line endings can change run identifiers.

```python
from pathlib import Path
from training.field_protocol import prepare, train, choose, export_selection
from training.fit import BACKBONES

manifest = prepare()
runs = [train(manifest, Path("runs/field"), name, progressive=True) for name in BACKBONES]
decision = choose(manifest, runs)
bundles = export_selection(manifest, decision)
print(manifest, decision, bundles)
```

Run one encoder per process for lower peak memory, as the notebook does. The comparison ranks mixed heads by validation macro F1 before temperature fitting, with a 0.01 tolerance that favors smaller encoders and then frozen weights. Do not mix completed and incomplete progressive runs or compare different partitions. Per architecture, a feature block holds at most 96 source photos. The configured batch size is 12. Keras applications own rescaling. Training uses original and augmented views, weighted heads, a decaying learning rate and early stopping. Fine-tuning uses new seeded views, depth 12 then 32, rates 0.00003 then 0.000008, frozen batch normalization and a weighted auxiliary domain loss. The two small heads share one encoder and one seven-logit output. The field schema is incompatible with the app release format.

Use `python -m training.field_benchmark MANIFEST_DIR BUNDLE_DIR --threads 1` and repeat with 2. Use a fresh process for each. Only verified local artifacts are suitable. For a previously saved full baseline, `python -m training.field_reference MANIFEST_DIR ORIGINAL_FP32_DIR MIXED_DIR NEW_OUTPUT_JSON` keeps its own temperature, then compares the same frozen model with a separate mixed domain gate. The output must be new. Candidate hashes verify integrity relative to local manifests. They do not authenticate files supplied by strangers.

### Other standalone research notebooks

- [Oral camera views](notebooks/Guardian_AI_Oral_Views.ipynb) uses the permitted SMART-OM normal subset only, up to 0.46 GB of ranges, one view per participant, a separate camp and non-target views. It does not classify oral disease.
- [Skin](notebooks/Guardian_AI_Skin.ipynb) uses a 484 MB PAD shard, the first image per patient in that shard, source fold 0 held out and two study labels plus other. The sample cannot establish performance by skin tone or on Indian users.
- [Reptiles](notebooks/Guardian_AI_Reptile.ipynb) rechecks 96 Indian occurrences and approximately 14 MB of licensed images, reserves one entire gecko species and stores credits locally. Allow time for serial metadata requests. Any changed photo, licence or taxon can halt the run. Reproduce locally with `from training.gbif_study import run` then `run(Path("data/gbif-frozen-96"), Path("runs/wild-shift"))`.

For these smaller pilots, allow 15–90 minutes including installation, several GB of temporary disk and a free CPU runtime. This is an estimate. All code is embedded. No Drive mount. The two public clinical benchmarks discard temporary source images and models on normal completion. Only use an environment explicitly permitted to process the public benchmark. Prefer local execution when uncertain. Do not upload medical records or user scans. Destroy temporary runtimes after use. Health pilots deliberately restart after runtime loss. No clinical or wildlife output is approved for use.

Regenerate the four notebooks with `python -m training.build_field_notebooks`. The original generator remains separate.

## Run the original crop notebook

1. Open [Guardian_AI_Crop.ipynb in Colab](https://colab.research.google.com/github/vsicsishansinghbhadoria106-a11y/Guardian.AI/blob/codex/offline-ml/notebooks/Guardian_AI_Crop.ipynb). If GitHub access is restricted, use [Colab](https://colab.research.google.com/) and choose File → Upload notebook, then select [the local notebook](notebooks/Guardian_AI_Crop.ipynb). The source is embedded.
2. Use a standard Python 3.11–3.13 runtime. Select a free GPU if offered, otherwise CPU. Do not purchase units, enable billing or provide a model API key. [Free resource availability varies](https://research.google.com/colaboratory/faq.html).
3. Keep SIZE 160, COMPACT false, EXTERNAL true and USE_DRIVE true for the full comparison and recovery. Choose Runtime → Run all. Review the notebook and authorize the personal Drive mount only if comfortable with the access. The target is MyDrive/Guardian.AI/crop. USE_DRIVE false runs in temporary storage and cannot survive runtime deletion. Keep outputs private.
4. After disconnection, reconnect and rerun all cells with unchanged settings. Data and the Python environment can be recreated in the temporary runtime. The matching experiment directory restores feature chunks, head training and validation results. An interrupted export can be recomputed. Check both precision folders for evaluation and manifest files, the confusion tables and CPU reports. Do not put patient photos or app uploads in Colab.

The [isolated environment setup](https://pip.pypa.io/en/stable/topics/python-option/) uses the notebook interpreter's pip to target a separate Python environment. Local testing covered the notebook structure, embedded code, dependency metadata and equivalent training steps. No hosted Colab execution or actual GPU reconnect is claimed.

## Reproduce the laptop studies

Use separate environments for training and the preview. Activate a Python 3.12 training environment, use `python -m pip install -r training/requirements.txt`, then `python -m pip check`. The optional skin study adds PyArrow in training/requirements-pad.txt. Internet is needed to acquire public sources, dependencies and first-use ImageNet weights. The preview itself has no training path. Confirm current rights before new uses.

```powershell
python -m training.data data/plantvillage
python -m training.laptop --crop
python -m training.wildlife
python -m training.laptop --wildlife
```

The crop runner first trains three compact backbones, then the selected backbone on the full split. Existing checkpoints can be reused. New runs can have different IDs. The wildlife inventory is a live query. Keep data/wildlife/attribution.json and the private research files for exact replay. The observed laptop studies used [the versions in the results report](ML_RESULTS.md). The registry remains separate.

Use your own full crop directory in place of RUN. The verification command works on compact, full and reptile study directories. The additional experiment uses the FP32 export and its matching cached training features. It requires a compatible final ONNX Gemm operation and the local wildlife and PlantDoc samples. The diagnostics compare coverage on supported photos with errors on unrelated inputs.

```powershell
python -m training.laptop --verify .local/full/RUN
python -m training.laptop --probe .local/full/RUN
python -m training.domain_study .local/full/RUN
```

Use `python -m training.oral_views` for the public SMART-OM camera-view study and `python -m training.clinical_bench` for the public PAD benchmark. Both are opt-in research programs with fixed sources. They require several GB of temporary disk space. They keep only an aggregate JSON under .local/oral or .local/skin on normal completion, including experiment parameters, counts, hashes, validation and test metrics. Temporary local photos, features, checkpoints and study models are discarded on exit. A power loss may leave temporary data. Treat .local as private. Neither program accepts app uploads or supplies a diagnosis.

## Other domains

Use `python -m training.reviewed data/DOMAIN/research.json` with an authorized local dataset. Required fields are domain, dataset (revision included), license, rights_reference, group_unit, reviewed_for_research, labels, and records. Each record has path relative to the manifest, label, pseudonymous group and pool (train, test or external). Include several independently reviewed examples of unsupported inputs in each partition. Never assume a background label. Test and external data cannot enter the training pool. Reserve separate sites, observers or clinics upstream. Mixed-label clusters are quarantined conservatively. Audit exclusions before trusting results. The loader treats review fields as researcher declarations, never as release approvals.

- Oral and skin require patient grouping, explicit clinical_data_reviewed, de-identification, research permission and human review of the target. Use random internal patient IDs across visits. Do not upload medical records to a notebook.
- Crop uses plant grouping. The automatic pilot uses the strongest available group, a publisher leaf ID. It does not establish distinct plants.
- Reptile uses observer grouping with observation and repeated-photo checks. The India pilot selects at most one photo per hashed recorder name across all taxa, with only CC BY 4.0 or CC0 media. Preserve the local attribution record. Observer name variants may still leak, and two lizards cannot represent Indian reptiles.

Scores are model outputs, never clinical risk. The confusion rows are truth, columns are predictions, and the final selective column includes every abstention. Raw macro F1 includes the negative class. Undefined ratios are null, with missing-class F1 contributing zero to macro F1. Compare coverage and accepted error together, report unknown false acceptance separately and never hide unsupported classes.

## Additional standalone studies · 25 December 2026

**First new training run** · [Skin Expanded in Colab](https://colab.research.google.com/github/vsicsishansinghbhadoria106-a11y/Guardian.AI/blob/1abc681b4b919e0aada1e32ee62dfcc1572e1029/notebooks/Guardian_AI_Skin_Expanded.ipynb) · [local copy](notebooks/Guardian_AI_Skin_Expanded.ipynb). This is the remaining new fit. The crop, reptile and oral experiments already have local results. No medical use, individual scan input, online inference or release integration.

1. Use a fresh, free Python 3 runtime with standard RAM and a T4 if offered. CPU is supported. Use only an environment permitted for the public research dataset. Do not purchase units. No account secrets, patient uploads or Drive connection are required by these clinical studies.
2. Budget 3.61 GB for PAD, several GB for packages and at least 15 GB of temporary workspace. Plan 45–180 minutes on a free accelerator. Transfer speeds and quota may extend this estimate. Check the dataset terms and the embedded code. Use Runtime → Run all with defaults.
3. Confirm the isolated Python preflight and device count. Watch for eight verified shards. The first establishes the patient exclusion list from the previous pilot. Before pixel and duplicate filtering expect 440 train, 223 validation, 222 calibration and 219 test. Only pixels enter the model. Check the actual exclusions, held-out confusion matrix, rejection rates and FP32 comparison. Stop on any rights, hash, patient-fold or archive failure.
4. Review only the aggregate counts, parity and confusion statistics. No patient IDs, images or models should be shared. On normal completion temporary source data, features, optimizer checkpoints and weights are removed. The aggregate report is kept within the runtime so rerunning its output cell does not repeat training. Dispose of the runtime afterward. Loss of a clinical runtime requires a fresh run. No actual Colab reconnect test is claimed.
5. HIBA remains outside this notebook. The [reserved-source adapter](training/hiba.py) verifies CSV revision, photo permissions, one clinical image per patient, a separate reviewed image digest inventory and near-duplicates. Once clinical reviewers authorize the endpoint and evaluation protocol, its local return value can feed the existing exporter's optional external argument in a separate reviewed study. The current training path never calls it. No HIBA threshold selection or result is authorized by these instructions.

| Reproduction only | Data transfer | Free runtime estimate | Storage and recovery |
|---|---:|---|---|
| [Indian reptiles](https://colab.research.google.com/github/vsicsishansinghbhadoria106-a11y/Guardian.AI/blob/1abc681b4b919e0aada1e32ee62dfcc1572e1029/notebooks/Guardian_AI_Reptile_India.ipynb) | 18.1 MB plus metadata | CPU 15–60 min | Optional private Drive, default off. Restore matching feature chunks, head moments, epoch and best state. Keep attribution. |
| [Oral categories](https://colab.research.google.com/github/vsicsishansinghbhadoria106-a11y/Guardian.AI/blob/1abc681b4b919e0aada1e32ee62dfcc1572e1029/notebooks/Guardian_AI_Oral_Conditions.ipynb) | 538 MB | CPU 20–90 min | Ephemeral clinical workflow. No Drive or retained weights. Separate from oral camera views. |
| [Matched crop transfer](https://colab.research.google.com/github/vsicsishansinghbhadoria106-a11y/Guardian.AI/blob/1abc681b4b919e0aada1e32ee62dfcc1572e1029/notebooks/Guardian_AI_Crop_Transfer.ipynb) | Approximately 0.7 GB | CPU 30–120 min | Optional private Drive, default off. Restore source-matched feature blocks and head checkpoints. No independent scoring cell. |

These estimates include data transfer and fitting. Hosted durations have yet to be measured. Allow 15 GB temporary storage including packages. All new studies use MobileNetV3Small and 160 px RGB with batch sizes of 8 for clinical and reptile, 12 for field transfer. The matched crop study compares development heads only and deliberately produces no deployment bundle. It provides no reason to repeat the original T4 comparison. To resume a nonclinical run after runtime loss, use the identical pinned revision, private folder and settings with USE_DRIVE enabled from the first run. Only use your own trusted folder. A changed source or installation can change the run ID. Do not edit the verification checks.

Regenerate with `python -m training.build_notebook` followed by `python -m training.build_field_notebooks`. The original crop recipe is preserved. All nine notebooks share the same output bridge. See [measured outcomes](ML_RESULTS.md), [field transfer](FIELD_RESULTS.md) and [source ledger](DATASET_RESEARCH.md).

## Planning disjoint field cohorts

Run `python -m training.farm_audit .local/field-catalogue.json` on a private, curator-reviewed inventory before admitting new imagery. [Synthetic example](tests/test_farm_audit.py) · [validator](training/farm_audit.py). The command produces a stable inventory digest, farm counts, development class totals and the number of sealed frames. It has no input for test predictions and does not fetch photographs or change the original manifests.

- The two JSON keys are `sources` and `rows`. Each source key maps to a fixed `scope` of `development` or `locked` and a `rights` SHA-256 identifying the reviewed permission record. Do not register previously probed sources or mirrors under new names.
- Each row describes an original. Use stable, anonymized, globally reconciled lowercase IDs for `source`, `region`, `farm`, `plant`, `session` and `parent`. Use the 64-character lowercase hex SHA-256 for the original bytes (`sha256`), decoded RGB fingerprint (`pixels`) and adjudication record (`review`). The 16-character hex `dhash` follows [fingerprint](training/data.py). The reviewer keeps supporting documents separately.
- Supply a predeclared `split` of `train`, `validation`, `calibration` or `locked`. Development rows require a `label` from `early_blight`, `late_blight`, `healthy` or `__unknown__`. Keep the label field absent from every locked row. Require confirmed controls and unsupported cases in each development role. A separate custodian must verify independent case coverage.
- The tool checks supplied metadata for contradictions. It cannot authenticate a reviewer, verify consent, find aliases automatically or prove independence from an omitted source. Before fitting, verify original records, compare pixels and transformed views against the actual prior inventory, and freeze the membership digest. Keep locked labels and outcomes separate. No existing data source has been admitted by this tool.

## Aggregate decision review

Use `python -m training.decision_review skin PATH_TO_AGGREGATE_JSON` on an authorized private aggregate report from the pinned Skin Expanded study. The same command takes `oral` for the condition study or `reptile` for the India FP32 evaluation. No changes to a running Colab notebook, Drive mount, credentials, image transfer or training are required. If only the printed confusion matrices are available, `training.decision_review.analyze` can compute counts with the exact label order. It cannot verify the original split, model bytes or numerical parity from printed counts alone. Never use this utility to open a new independent test.

The additional check reports supported coverage, accepted accuracy, unsupported acceptance, class recall, Wilson intervals and correct top labels lost to abstention. Undefined accepted accuracy stays undefined. Independently check the source and graph before interpreting supplied summaries. Treat output as educational research only.

## Reproducible field checks

- `python -m training.assam_reserve` reads only the source record and last 750,000 bytes including the verified metadata. Use `--download` only when authorized to store the open research collection. It resumes the private archive inside .local, verifies both whole-file digests and checks the ZIP directory and CSV. A digest failure leaves the partial file isolated. Preserve it for investigation. Do not use the earlier release as another cohort.
- `python -m training.assam_overlap PATH_TO_DEVELOPMENT_SPLITS` compares the verified archive to the private development inventory. Pass the versioned folder containing train.json for the 1,098-image field study. The checker requires the exact 5,206-image reference fingerprint set, including all 4,652 retained PlantVillage files and the original 48 PlantDoc probes. It screens decoded RGB equality and 64-bit difference hashes at Hamming distance up to four, including mirrored and quarter-turn views of the new images. Transitive matches are candidates for review. The program has no scoring, fitting or split assignment path. It outputs only aggregate counts. Never pass a locked manifest.
- `python -m training.source_probe PATH_TO_DEVELOPMENT_SPLITS` reproduces the center and border color comparison. `python -m training.field_negatives` requires the previous private MobileNetV3Small feature caches. Neither experiment consumes Assam, OLID I or any private user photographs. See [field outcomes](FIELD_RESULTS.md) and the [updated dataset review](DATASET_RESEARCH.md#real-world-sources--25-december-follow-up).

## India-only studies · current policy

All notebook links above are historical research references. No India-only GPU run is approved. Follow the [study procedure](INDIA_MODEL_ROADMAP.md) and [source restrictions](INDIA_DATASET_RESEARCH.md). New modules are separate from all nine notebooks and the app. No new training dependencies are required.

- `python -m training.india_policy PLAN.json --development PRIVATE_ORIGINALS` checks a reviewed private plan and development bytes. The default empty approval mapping intentionally prevents self-authorization. The locked inventory contains no image paths or outcomes.
- `python -m training.india_crop PLAN.json PRIVATE_ORIGINALS` checks equal-sized tomato arms without training.
- `training.india_evaluation.validation_report` requires exactly the validation keys. Supply raw logits per key and record genuine quality failures as None. Use `check_candidates` on the set of candidate directories for duplicate binary and mapping checks. These functions never make a release decision.
- `python -m training.india_oral_audit` uses the pinned historical directory in memory. It does not extract images. `training.india_wildlife` is a separate public intake study requiring the three historical pools and private attribution. Its snapshots are QC only. `python -m training.india_wildlife_originals` rechecks records and compares original JPEGs in memory against the candidate snapshots. Live sources may change.
- Use the pre-existing aggregate-only reviewer for Skin Expanded if authorized output arrives. Do not import its Brazilian data into India studies. Keep clinical work off Drive.

## Run All notebooks for the India track · 25 December 2026

Updated 1 January 2027. All four links use revision `e06d578`, verified against the GitHub files.

These four pinned notebooks are executable **eligibility checks** right now. No approved Indian study is registered. Running them today prints the specific missing evidence before installing packages or fetching any images. No need to select a GPU. A newer reviewed revision is required to train, never edit the approval list yourself.

| Scanner | Pinned Colab notebook | What prevents training today |
|---|---|---|
| Tomato | [Open crop](https://colab.research.google.com/github/vsicsishansinghbhadoria106-a11y/Guardian.AI/blob/e06d578213a9acb44e7b0b97a021ef1fd7f226ac/notebooks/india/Guardian_AI_IN_Crop.ipynb) | No reviewed Indian field cohort for all three classes and independent farms |
| Reptile | [Open reptile](https://colab.research.google.com/github/vsicsishansinghbhadoria106-a11y/Guardian.AI/blob/e06d578213a9acb44e7b0b97a021ef1fd7f226ac/notebooks/india/Guardian_AI_IN_Reptile.ipynb) | Insufficient contributors and expert-confirmed lookalikes |
| Skin | [Open skin](https://colab.research.google.com/github/vsicsishansinghbhadoria106-a11y/Guardian.AI/blob/e06d578213a9acb44e7b0b97a021ef1fd7f226ac/notebooks/india/Guardian_AI_IN_Skin.ipynb) | No eligible Indian patient-linked source or clinical cloud authorization |
| Oral | [Open oral](https://colab.research.google.com/github/vsicsishansinghbhadoria106-a11y/Guardian.AI/blob/e06d578213a9acb44e7b0b97a021ef1fd7f226ac/notebooks/india/Guardian_AI_IN_Oral.ipynb) | No new approved independent clinical source or cloud authorization |

After a source and split are approved, the intended public research workflow is **open the reviewed link → select a free T4 if available → Run all**. An approved study checks the archive, verifies content and assignment, and uses the automatically available device. CPU runs take longer. Do not purchase compute. Public nonclinical jobs can resume from feature chunks and per-epoch optimizer checkpoints in a surviving runtime. A discarded runtime loses temporary files. There is no Drive mount. The local clinical engine retains aggregate results only and disallows even a reviewed clinical job in Colab in this revision. Never put patient images into these notebooks.

### Tomato validation reports

The [package verifier](training/india_policy.py) checks crop originals for reflections and rotations after checking the approved plan and individual file digests. A potential cross-split copy blocks training. The separate `python -m training.india_crop_copies` command checks the two already verified local catalogues for [possible copies](FIELD_RESULTS.md#tomato-photo-overlap-and-camera-checks--1-january-2027) without downloading or assigning training data.

For an approved crop run, `validation` reports the raw confusion matrix and model-only metrics across all validation images. Individual logits stay out of the results package. Use `offline_validation.final` for the end-to-end matrix, coverage, false rejection and unsupported acceptance. `retake_reasons` breaks down image size, exposure and contrast failures. Inspect the per-class denominators. When no predictions are accepted, accepted accuracy is undefined.

### Automation contract for maintainers

- Only an explicit code-reviewed job in [india_jobs.py](training/india_jobs.py) may request a direct HTTPS development ZIP. Pin URL, byte count, content SHA-256, licence, attribution and separate cloud and artifact permissions. No user uploads, live discovery, scripts or credentials. Source-specific adapters must create the approved input archive in an authorized environment first. A raw RAR, historical experiment, metadata listing or open photo licence cannot be used directly.
- The archive contains only `catalogue.json` and `originals/<sha256>`. A custodian supplies domain, ordered labels, source evidence hashes, reviewed development originals and a separate outcome-free reserve manifest. The archive must contain **no reserve photos**, even inside an unused directory. The reader rejects extra members, duplicates, unexpected dimensions or changed hashes. It does not trust filenames as diagnostic labels.
- [Partitioning](training/india_partition.py) groups all development identities transitively with perceptual neighbors and proposes an approximately 60/20/20 training, validation and calibration split. It searches up to 128 assignments with seed 2026. For tomatoes the target proportions apply to distinct field plants in each class. The allocator preserves capacity for two whole field farms per class per role. Check the resulting groups and matched training arms before any approval. It never derives independent test observations from development. Whole clinical sites stay together. Controlled crop captures go only to training. Conflicting or repeated files require curation. A candidate allocation cannot run until its exact digest is reviewed in [india_policy.py](training/india_policy.py).
- [Training](training/india_runner.py) uses 160 px RGB, frozen MobileNetV3Small and EfficientNetB0, a balanced linear head, a maximum of 25 epochs, validation-based stopping, dedicated temperature calibration and a comparison of raw and selective validation results. Three matched arms are used for tomato. Changes to data, split, implementation or environment create a different checkpoint key. The resulting plots show validation history and confusion matrices. Validation here covers verified decodable development images, not the complete application quality pipeline. No final-test scores are generated.
- FP32 exports are checked on validation inputs against native logits and final decisions on CPU. Results use a fresh directory per run. A shareable research ZIP includes aggregate configuration, calibration, metrics and history. A private nonclinical candidate package can include the ONNX, manifest and labels only with explicit model artifact permission. Never attach an image store or checkpoint directory.
- Regenerate using `python -m training.build_india_notebooks`. The nine original notebooks are unchanged. The new notebooks include their tested sources and requirements. Locally, all four guarded paths were executed with subprocesses and network blocked. A separate synthetic MobileNetV3Small CPU run exercised feature extraction, fitting, calibration and ONNX parity. Neither a live Colab GPU run nor a real Indian classifier result is claimed.

Use `python -m training.india_icvdd --archive` to obtain or recheck the public ICVDD files in the private research cache. The first transfer needs about 1.83 GB. Use `python -m training.india_icvdd_audit` with Windows bsdtar to verify both SHA-256 pins, stream the JPEGs and measure duplication and folder agreement. Neither command creates a training plan or reads a protected test.

### Local source checks · 28 December 2026

Use `python -m training.india_source_probe PLAN.json PRIVATE_TRAINING_STORE` for an approved crop plan only. It reads the training representatives in the controlled and field arms for supported labels. It groups them by label, state and recorded camera model and compares equal-area border and center statistics on disjoint training farms. Missing phone models and unmatched frames do not supply pairs. A small or unbalanced cohort can fail before scoring. The output contains aggregate source counts and a pair digest. No condition model is trained.

The private wildlife collector accepts repeated `--species` arguments, zero-based `--start-page`, `--pages` and a per-species `--target`. Each page requests 200 records. Use a new run folder and preserve the earlier attributions for overlap checks. Live results can change. Run the clinical linkage audit separately for each domain using custodian pseudonyms shared across the relevant studies. Repeated images within a task and contradictory encounter links stop the check. Keep all clinical material local.

Use `python -m training.india_ibp` for an aggregate check of GBIF metadata for India Biodiversity Portal. The command never downloads media. Keep it separate from iNaturalist intake.

The [Tomato-Village-OD audit](training/india_tomato_village.py) is limited to private noncommercial research and publication under the [two required source credits and terms](INDIA_DATASET_RESEARCH.md#rajasthan-field-benchmark). Run `python -m training.india_tomato_village` for the 322,581,693-byte release. It checks the current source and terms, resumes verified ranges, verifies the completed archive against MD5 and a pinned SHA-256, then checks split membership, training hashes and per-frame counts in both annotation formats. Only aggregate timing and label evidence is reported. It never reads the validation or test annotation files. The archive stays in ignored storage. It never creates a study job. Do not substitute a different release, include this in Colab or distribute its files.

Run `python -m training.india_reptile_catalogues` to compare seven additional GBIF datasets with their linked Zenodo file manifests. Only metadata is requested. The aggregate counts do not certify image rights or biological status. The 13 new search names in `training.india_wildlife.ADDITIONAL` have pinned GBIF species keys and require a matching Squamata lineage. A taxonomy change needs review.

Use `python -m training.india_mendeley all` to recheck Sikkim v3 and Maharashtra v1. This requests public metadata only. It also checks complete files already present under the original publisher filenames in `.local/india-catalogues/sikkim-v3` and `.local/india-catalogues/dapoli-v1`. Missing files report `archive_verified=false`. A changed licence, version, source tree or checksum stops the check. No training roles or extraction follow.

For a local metadata-only scale check run `python -m training.india_tomato_geometry` with the previously authorized and pinned Rajasthan archive. The [results and terms](FIELD_RESULTS.md#rajasthan-annotation-scale--29-december-2026) cover training box geometry only. No extraction, augmentation or evaluation.

Run `python -m training.india_wildlife_coverage` in the private research checkout to verify the eight published intake summaries against existing local QC copies and aggregate hashes without network access. The first 17 original receipts exist only in aggregate. The tool cannot reproduce their original hash from smaller copies. The report separates the other 47 individual receipts. Use it to find coverage gaps before a new search. Do not treat a QC observation as an independent animal.

Use `python -m training.india_code_versions` to compare only the public JSON metadata for CODE v4 and v5. The script refuses redirects and non-JSON responses. Declared file overlaps require custodian review. It does not read clinical files or authorize use. The local linkage audit flags shared perceptual families across patients even in one role. Never share a linkage ledger.

### Offline resolution benchmark · 29 December 2026

Run `python -m training.india_size_bench` in the existing local **training** environment with psutil. It requires the two reviewed generic ImageNet weight files under `$KERAS_HOME/models` (default `.local/keras/models`). See the [filenames and SHA-256 pins](training/india_size_bench.py). A missing or mismatched file stops export. The script requires no downloads, real images, training or GPU. It creates temporary Keras and ONNX files and runs one CPU worker per configuration. It prints aggregate JSON rows and discards the temporary files on normal exit. A graph, parity or child-process failure stops the comparison. Use only a complete set of eight rows.

The [target laptop results](ML_RESULTS.md#synthetic-cpu-sizing--29-december-2026) measure one synthetic image. Repeat on permitted, representative inputs before any model decision.

### Paired Indian tomato validation

Run `python -m training.india_crop_pair` in the research environment. Current behavior is a readiness check only. A future reviewed crop job would need `resolution_comparison` explicitly set to true, in addition to the job and plan reviews. No caller-specified model, download URL, holdout labels or arbitrary archive can be supplied to this entry point.

The local study reuses [matched plant selection](training/india_crop.py) and [the India runner](training/india_runner.py). For each controlled, field and mixed arm it compares 160 and 224 pixels under MobileNetV3Small and EfficientNetB0. This means 12 fits and six paired reports if enabled. Plant selection, field negatives, architecture, seed, batch size, training budget and validation membership stay fixed within each pair. Calibration temperature is fitted separately. Threshold 0.75 and margin 0.15 remain research settings. Each fit has its own checkpoint key. Reruns create fresh report folders. Keep all artifacts private.

The local reports include the original parity-checked scores before quality screening, then the validation metrics with the corresponding input-size, brightness and contrast checks. A quality failure counts as withholding the answer. The last row is unknown truth and the last column is withheld. Transition keys use the report's zero-based label order for final decisions from 160 to 224. Metrics include class recall, supported macro F1, accepted accuracy including false acceptances in its denominator, coverage, false rejection, false acceptance, calibration and confident errors. No outcome or file is read from the independent reserve.

The paired difference is 224 minus 160. The [comparison](training/india_crop_pair.py) samples the same validation farms with replacement for both sizes, 10,000 times with seed 2026. Each selected farm contributes all its validation photographs. Intervals are descriptive percentiles for the development cohort. A missing denominator in any draw or identical bounds suppresses the interval. These results cannot substitute for the predeclared final test or an independent reviewer. The utility nominates no winner and registers no model.

The local comparison retains the original validation reports. Its additional `matched_coverage` section compares resolutions at the largest positive number of accepted supported photographs both can achieve by keeping or tightening their confidence thresholds. No tied score is split. The margin stays at 0.15. Unsupported examples do not set the cutoff and still count against accuracy if accepted. Quality failures remain in the denominator for coverage. When there is no common positive count the comparison is unavailable. These cutoffs describe development data only.

### Farm sensitivity in paired tomato reports

Use the `farm_sensitivity` section alongside the original photo-weighted metrics. Each metric array is ordered 160 then 224. Within each reference class the analysis gives equal weight to views of a plant, then equal weight to plants on the same farm, then equal weight to farms where the class occurs. Withheld supported photos count as missed, including quality failures. Unknowns use false acceptance. Report the lowest supported farm recall, highest unsupported farm acceptance, photo counts, plant counts, farm counts and largest farm share.

The balanced macro recall averages the three supported recalls. Its delta is 224 minus 160. Drop each supported farm in turn from all its classes and recalculate the delta. The range shows whether the result depends on a single site. `opposite_directions` means the leave-one-farm-out deltas include both gains and losses. This range measures sensitivity to site composition. It has no confidence level. Review reversals before any model choice. Do not tune on the reserve. The paired entry point requires each plant and session to belong to one farm, each parent to one plant and session, and each farm to one state before fitting.

### Local tomato archive audit

Use the research environment, with an isolated `py7zr==1.1.5` for the Dapoli reader only. The two sources are CC BY 4.0. See [attribution, version pins and scope](INDIA_DATASET_RESEARCH.md#verified-indian-tomato-archives--29-december-2026). Allow 682,237,248 bytes for the original downloads plus temporary space. The ignored local catalogue directory contains the original archives. Never commit it.

```powershell
python -m training.india_crop_fetch all
python -m training.india_tomato_qc all
```

The first command contacts the DOI and publisher, checks the CC BY 4.0 listing and pinned file details, then verifies or acquires each exact archive. Interrupted transfers retain their partial file. A resumed response must supply the expected range or match the entire saved prefix. A failed checksum cannot create the verified cache entry. Keep blocked files closed. The second command runs offline, verifies the cached archives again and reports aggregate file, image quality and overlap counts. Each command also accepts `sikkim` or `dapoli` individually. The reader streams one photo at a time. Exact duplicate checks use file and decoded RGB SHA-256, with dHash distance at most four for possible near duplicates. Frames larger than 16 megapixels stay out of pixel analysis. No plant IDs, split or model are generated.

### Sikkim provenance review

After archive verification, run `python -m training.india_sikkim_review` locally. It emits [aggregate timing counts](INDIA_DATASET_RESEARCH.md#sikkim-capture-timing-review) only. The optional `--worksheet` creates the ignored `.local/india-catalogues/sikkim-v3/review.json` exactly once. Each entry has the original file digest and direct peers within 30 seconds using the same camera model tag. This window prioritizes manual review. It has no role in model decisions, duplicate grouping or split selection.

Keep the worksheet private. Farm, plant, parent, session, reference label, capture evidence and pathology review start empty. Use source-backed pseudonymous identities and documented review evidence only. The worksheet contains no times, devices, image paths, labels from filenames or photos. A filled worksheet cannot authorize training. Recheck the source review and full India policy separately.

### Rechecking tomato field evidence

- Run `python -m training.india_mendeley sikkim-versions` for the three publisher listings and DOI records. Run `python -m training.india_tomato_sources` for the [annotation and archive checks](INDIA_DATASET_RESEARCH.md#farmer-submissions-and-archive-reuse--30-december-2026). The latter requires the existing pinned PlantVillage directory index. Both commands request public metadata only.
- Run `python -m training.india_crop_framing` offline for [the geometry audit](FIELD_RESULTS.md#tomato-framing-and-farm-sampling--30-december-2026) after checking the Sikkim archive. It compares the current resize with the dimensions and brightness of proportionally fitted inputs. The production image preprocessing and classifier settings stay unchanged.
- Run `python -m training.india_sikkim_review --check` to reconcile the private worksheet with the verified archive. The command reads the original files and prints counts only. It never edits the worksheet. [All current records still lack review evidence](INDIA_DATASET_RESEARCH.md#sikkim-version-identity-and-annotation-evidence--30-december-2026).

For private intake, retain the original rows, file hashes and peer lists. Leave missing values null. Capture records require all four source-backed pseudonyms as lowercase 64-character hexadecimal digests and a `capture_evidence` digest. Supply a confirmed `reference_label` together with a `pathology_review` digest. Use `early_blight`, `late_blight`, `healthy` or a positively reviewed unsupported example (`__unknown__`). Leave ambiguous and mixed cases unresolved pending adjudication.

Each document digest refers to a local file named by its SHA-256 in the adjacent ignored `evidence` directory, up to 8,000,000 bytes each. Keep direct identifiers and contact data out. This step verifies integrity and consistency only. A human reviewer must still verify what the documents establish. Submitted counts confer no eligibility or authority to train.

### Tomato development checks · 31 December 2026

The crop preflight reports `field_overlap` for training, validation and calibration separately. Each row and column uses the listed label order. A diagonal cell counts farms or states with that label. Off-diagonal cells count those with both. Compare the number of single-label farms to the total. Sparse overlap can hide reliance on location cues. The tables describe all eligible field records in a role before arm sampling. They exclude the reserve.

Run `python -m training.india_khetleaf --fetch` for [the pinned non-target collection](INDIA_DATASET_RESEARCH.md#khetleaf-v10). Allow 345 MB plus the downloader's 2 GB free-space margin. The licence permits research with attribution. The downloader rechecks the record and resumes from completed ranges. Omit `--fetch` for a fully local check. Only publisher training entries reach the JPEG reader after the manifest and archive checks. No source scripts run. Keep the original archive, aggregate QC files and incomplete downloads in ignored storage.

An optional CPU integration test uses the research environment with `KERAS_HOME` pointing to the verified local ImageNet cache. Run `python -m unittest discover -s tests -p smoke_india_tomato.py -v`. This exercise blocks network connections, packages generated JPEG textures, tests archive intake with a temporary synthetic pin, fits the field arm for two epochs per configuration, calibrates and checks both FP32 exports at each of two resolutions. It deletes temporary fixtures on exit and leaves all real studies closed. It is separate from fast test discovery.

## Sikkim examples

The [offline example comparison](ML_RESULTS.md#sikkim-tomato-comparison--1-january-2027) is separate from the training notebooks. Use **Dataset examples → Check image** in the crop module. Camera photos and unmatched uploads receive a quality check only. No GPU, internet connection or account is required for a prepared installation.

For maintainers on a fresh clone, run the following once from the repository root in a separate Python 3.12 research environment. Keep the ordinary Streamlit environment unchanged.

```powershell
python -m pip install -r training/requirements.txt
python -m training.prepare_sikkim_examples --fetch
```

This verifies the public Sikkim v3 DOI, rights, publisher ZIP (170,561,971 bytes) and generic Keras ImageNet weights. The offline rebuild can omit `--fetch` with both sources already cached. Only original tomato files enter this example collection. ImageNet has no India-only provenance. The [builder](training/prepare_sikkim_examples.py) uses checksum-pinned assets and an immutable comparison index. If results differ, stop and investigate the source or feature extractor. Do not replace the pin to hide a mismatch.

The 82 JPEGs, feature matrix and index stay in the ignored `.local/sikkim-examples-v3` folder. The Streamlit process does not import TensorFlow or research code. It verifies example identities, performs the comparison on CPU and rejects an altered index, damaged vector file or mismatched neighbour. No new model or dataset is registered.
