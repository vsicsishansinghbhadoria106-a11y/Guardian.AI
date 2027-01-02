# Decision log · 25 December 2026

**Established** · Preserve Guardian.AI, the original commit and all five modules. Budget ₹0. No legacy model has adequate provenance. No provider calls or major rewrite during audit. Branches backup/original-f3ab8d0 and develop start at f3ab8d0. Documentation is isolated on codex/initial-audit.

**Implemented on feature/branding-and-ui** · Retain Streamlit, use a local v2 component for the landing page, native widgets for uploads and chat, and local SVGs and CSS for animation. No external assets or cloud classifiers are required. Show image properties and withhold unvalidated predictions. Share only the textual image check with the local assistant and preserve the conversation until cleared.

**Approved and implemented** · Keep Streamlit. Separate local photo handling, bilingual retrieval, model contracts, evaluation and research utilities. Avoid a second service on the laptop. Disable external providers. The frontend is frozen pending explicit authorization. Chat passes just the prior message to the local retrieval function for follow-up. Keep image checks textual.

**Model release** · Pin a version and manifest digest in reviewed code. Bind preprocessing, label order, model bytes, calibration and evaluation to the same bundle. Keep all four domain entries empty. A trained reject class and score/margin tests do not prove safe rejection of unseen inputs. Existing historical models cannot satisfy the contract.

**Training and evidence** · Use 160 px frozen ImageNet features and an early-stopped, class-weighted head for inexpensive research. The compact validation comparison selected MobileNetV3Small under a predeclared size tie-break. Only that encoder was scaled to all retained crop examples locally. Compare FP32 and static INT8 again on each target device. FP32 performed better here. The field probe showed substantial error even after abstention. A follow-up similarity check rejected the unrelated sample but almost all supported field examples too. Keep it experimental and collect independently reviewed field data.

**Source selection** · Limit oral research to camera views. Use published PAD-UFES-20 categories for an image-only benchmark under the publisher's research conditions. Keep only aggregate clinical study results. Separately sample Indian lizards with individual photo permission and one image per recorder. Site, geography, expert review and deployment rights remain open. See [dataset decisions](DATASET_RESEARCH.md).

**Git** · After regression checks, fast-forward develop to 9923c76 and keep subsequent work on codex/offline-ml. Preserve the original, private backup and main. No public deployment.

## Field reliability · 17 December 2026

- Continue on codex/field-reliability from the pushed offline-ml baseline. Preserve the original notebook, the application UI, private backup, releases and previous run directories.
- Prioritize source diversity and comparable rejection tests over class expansion. The mixed recipe is a development experiment. Retain MobileNetV3Small FP32 as the laptop reference. A second domain head can share features to avoid a second encoder pass. Its current gate rejects too many valid field photos. Neither higher validation F1 nor zero unrelated accepts is sufficient.
- Freeze training, validation, calibration, controlled development, external development and unrelated probes separately. Generic PlantDoc leaves have no confirmed healthy status. Keep OLID I unscored, with its limited scope documented. Require a new truly independent cohort for blight. No private data, raw photos, observer details or checkpoints in Git.
- Use ephemeral public view and skin pilots with patient grouping. The reptile study separates an entire background species, and earlier observer groups remain development evidence. Defer clinical and safety conclusions. Keep offline assistance bounded to reviewed content and a single supplied prior reply.

## Colab archive and output handling · 18 December 2026

- Read verified ZIP tails through the existing offset-aware window. [Python’s ZIP64 reader](https://github.com/python/cpython/blob/3.12/Lib/zipfile/__init__.py#L219-L266) can follow an absolute locator before listing members. Preserve the original address space during parsing and use the returned member offsets directly. Keep the same bounded downloads, checksums and CRC checks.
- Forward combined child output through the kernel so Colab displays progress, exceptions and CPU measurements. Hide HTTP URLs in those lines and stop on nonzero exit. Never echo entire command arguments into a failure message. This change does not alter the study or the release criteria.

## Selection and research boundaries · 25 December 2026

- Compare equal crop counts under one feature extractor, seed and optimizer. Withhold a nomination if any supported class has zero recall or if all inputs are rejected. Select with field validation, then estimate temperature on a distinct calibration cohort. The small SLIF groups cannot establish farm separation. Keep field errors visible when comparing against controlled accuracy.
- Separate unknown taxa from rejection training. Require both useful supported coverage and low false acceptance. Test the wolf snake and krait pair in both directions. Never infer handling safety.
- Use the SMART-OM image labels separately from camera views. Hold out camp W. Exclude ungroupable cancer photos. For skin, exclude the first PAD shard's participants from the entire new study. SCC and MEL belong to the rejection group. Abstention cannot establish that a lesion is benign. Keep HIBA closed until its protocol, clinical endpoint, photo rights and hashes have been reviewed.
- Schedule Skin Expanded first because it contributes new patients. Reproduce the other three runs only to investigate a concrete change or failure. Keep health data, checkpoints and graphs in a temporary runtime. Keep the other studies' optional checkpoints private.
- Use explicit topic and intent matches plus one response of context for local lessons. Preserve urgent handling and refusal priority. Reconsider approximate retrieval after collecting a reviewed multilingual challenge set.

## New field evidence and report handling · 25 December 2026

- Quarantine the complete Assam site. Its releases share image inventories and the metadata dates conflict with the stated sampling window. Keep source IDs distinct from verified plant identity. Resolve provenance and eligibility before assigning an independent role.
- Continue measuring supported recall and coverage alongside false acceptance. At the same 314-image budget, changing the negative source reduced unrelated acceptance but also reduced field coverage. Neither variant provides a replacement for the baseline. Border color distinguishes collections even after matching class frequencies. Prioritize independent development backgrounds and new capture groups.
- Keep the original thresholds and raw predictions intact for the clinical and wildlife studies. Report which correct predictions were suppressed using aggregate counts. Removing uncertainty rejection indiscriminately would also expose wrong answers.
- Respond to explicit language changes with the same locally authored answer and level of detail. Preserve the last-turn limit and emergency guidance. No arbitrary translation or new provider.

## 25 December 2026 · India-only task data

Require collection evidence for all future training, validation, calibration and locked inputs, including photographic unknowns. A public download, author address or species range alone is inadequate. Pin the complete reviewed private plan in code. No pins exist yet. Reserve separate states and collections in the new study design and retain older probes as historical evidence only. Keep both Assam releases quarantined. Use matched Indian field versus controlled training before another GPU experiment. Camera views and oral conditions share participants and require coordinated partitioning.

## 25 December 2026 · Automation without automatic authorization

Use separate reviewed job and split pins. The owner never needs to hand-author a manifest or edit notebook cells. Research curators must verify original data and role assignments before an adapter is enabled. No clinical processing in Colab on the current revision. No checkpoint, features or model leave a clinical study. Species-level tomato records remain unlabelled. Dates and timestamps can diagnose possible bursts but do not define independent biological groups.

## 28 December 2026 · Capture effects and linkage evidence

Use only reviewed crop training frames for the India source diagnostic. Match within condition, state and EXIF phone model. Hold out connected farm, plant, session, parent and near-copy groups before projecting each pair. A distinguishable capture setting cannot establish the cause of classifier error. Keep excluded identities in wildlife counts and report repeat observers separately. Require separate clinical history checks per domain and consistent photo, sequence, visit, patient and site linkage even within a split. Reconcile differences between paper and catalogue versions before applying any new label or licence.

Keep Tomato-Village-OD limited to noncommercial provenance analysis of the authorized Zenodo release. Treat its partitions as previously published. Perceptual families and timing evidence cannot certify plant identity. Keep IBP occurrence licences separate from image rights. Missing fields remain unresolved even after a filtered query.

Keep additional Indian wildlife catalogue matches in metadata review when the living status, observer or media credits are missing. Review names against the accepted species key and GBIF lineage. Record identifiers do not substitute for individual animal or sequence evidence.

## 29 December 2026 · File and dataset evidence

Keep publisher file digests separate from verified local content. Require an exact source recheck before reporting a local archive match. Never assume a licence for a paper, label file or metadata table extends to the photographs.

Separate aggregate evidence for a whole download batch from individual original-file digests. Private quality renditions can verify the retained bytes and assist duplicate checks. Only the original payloads can reproduce the original checksums.

Group the two CODE releases together as an exposure risk. A catalogue-level checksum can flag potential reuse without proving or disproving patient identity. For both clinical domains, flag possible image matches assigned to different patients for local review. Hash similarities can occur by chance. Never silently merge patient identities.

Validate each new India FP32 graph before calculating the bundle hash. Reuse the [existing graph check](training/field_eval.py) for known disconnected normalization constants. Abort on any connected extra input. Preserve one FP32 image input, validation-set parity checks and the existing production contract.

Retain FP32 and both input sizes for a future matched tomato comparison. The [measured CPU cost](ML_RESULTS.md#synthetic-cpu-sizing--29-december-2026) alone gives no reason to trade away image detail or introduce quantization. Require field validation and separate candidate measurements before changing defaults.

## 29 December 2026 · Assistant priority approved

Handle possible bites and emergency symptoms before educational matches. Keep safety rules independent of approximate topic matching. Use only the most recent recognized assistant answer for context, with no stored user profile or network. Return to the India tomato scanner after the bounded assistant milestone.

Use bounded multilingual concept matching with conservative one-edit spelling candidates and explicit refusals. A neural retrieval model would add weights and runtime costs to this small library. Only an authored response can supply context or a citation. Keep the 588 example queries in development. Evaluate independently with unfamiliar phrasing and reviewers before wider use.

Compare resolution within each architecture and source arm before selecting any configuration. Resample farms in pairs and include every validation photo in coverage accounting. Do not interpret an undefined interval or uniformly rejected outputs as evidence of reliability. Preserve the existing Colab revision while all real cohorts are ineligible.

Use matching filenames and byte lengths to flag possible reused photographs during intake. Neither a matching pair nor a different pair proves byte identity or photographic independence. Require source, farm and plant records before any field comparison.

Retain photo-weighted performance for the expected photo stream. Also compare equal contributions per plant and farm within each class and check leave-one-farm-out sensitivity. Investigate disagreements before choosing a resolution. Reject contradictory capture relationships before fitting.

Sikkim folder labels cannot substitute for tomato pathology review. Do not treat the potato annotation sheet as evidence for tomato. Keep Dapoli Alternaria, mixed damage and leaf miner separate. No automatic mapping to early blight, healthy or generic unknown. Archive checks and quality passes establish neither plant independence nor diagnostic accuracy.

Use original capture times with matching camera model tags to prioritize provenance enquiries only. Preserve direct links, avoid transitive assumptions, and never infer plant identity, disease or independence from timestamps.

Farmer registration cannot establish a photo's capture state. Count distinct photo IDs before reviews and retain mixed conditions or expert disagreement explicitly. Never infer healthy controls or independent units from pooled listings.

## 30 December 2026 · Indian tomato validation

Sample distinct available farms before taking additional plants from the same farm. Keep equal numbers per condition and identical field negatives across experiments. Validate group relationships before matching. Do not discard a field collection because the first two plants in hash order happen to be from one farm.

Compare the two input sizes at the largest positive supported count both can attain using only stricter confidence cuts or their original cut. Never split a confidence tie to hit a target. Retain the complete original reports. This validation diagnostic cannot choose a deployment threshold. No access to independent labels or images.

## 30 December 2026 · Sparse field sites

Partition connected tomato development groups by distinct field plants per class. Keep all controlled captures and their connected groups in training. Reserve capacity for at least two field farms per label in each development role, including the unsupported label. A 60/20/20 target remains approximate. Sampling weights never justify breaking a site or assigning an old holdout to a new role.

A layout can meet the counts while every farm represents just one label. Check pairwise overlap in the new aggregate farm and state tables. Such confounding limits interpretation, even if the classes are balanced. A feasible assignment still requires source approval, a separate reserve, matched training arms and an exact review pin.

## 1 January 2027 · Tomato leakage and retakes

Horizontal flips are available during training. Screen transformed copies before fitting, including against existing outcome-free reserve hashes. Stop on conflicting groups and send candidates for review. Never assign identity from visual similarity. Keep the model-only report for comparison and include every offline retake in the end-to-end report. No change to operating thresholds.

## 1 January 2027 · Camera checks before tomato calibration

Fit temperature on camera-eligible field calibration photos only. Require at least two contributing farms per class after screening. Compare a deterministic single passing frame per plant as a sensitivity analysis. It cannot replace the primary temperature or alter thresholds based on validation. Report high-confidence errors per submission and per high-confidence acceptance separately.

## 1 January 2027 · Public dataset demonstration

The owner requested a working crop module restricted to available online data, without outreach. Use the publicly licensed Sikkim tomato subset only. Require exact membership before local visual comparison. Show the reference label, the estimated label and discrepancies together. The seven published folder names are for this exercise only. Preserve the three target classes and rejection policy in the separate research track.

The comparison uses a generic frozen image encoder and an excluded-query neighbour search. The index pins all reviewed comparisons. No training on unverified plants, release, cloud service or opening of independent tests follows. Personal photos remain outside this mode.

## 2 January 2027 · Crop prototype scope

The owner explicitly authorized new-photo analysis, crop controls, PDF, report follow-ups and optional external crop vision. Use only a verified unbilled Gemini project with opt-in for public crop images. Local CLIP screens subjects and supports limited visual comparisons. Keep provider output separate from the [reference-based guidance](CROP_REPORT_VERIFICATION.md). Retain the gallery as an optional lesson. Do not populate model releases, repurpose protected data, activate billing or start other modules. No retraining without a distinct research benefit.

## 2 January 2027 · Verification before naming

Use opt-in structured observations and a separate blind detail reading. Retain the previous reader for weak host identity or primary unavailability. Local rules verify host, tissue and distinguishing morphology. Explanations, references, management and treatment limits remain local. Preserve unresolved and minor cases explicitly. [Model comparison](CROP_MODEL_COMPARISON.md) rules out a simple margin cut or forced four-host CPU classifier. The new 56 share sources with development and are examined evidence only.
