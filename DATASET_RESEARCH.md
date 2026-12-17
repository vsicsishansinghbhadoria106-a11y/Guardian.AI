# Guardian.AI dataset research and pilot inventory

Reviewed 17 December 2026. Counts below are publisher claims unless marked measured. Public visibility, data access, permission for a particular use, and fitness for deployment are separate decisions. No private photos, datasets, checkpoints or API keys belong in this repository.

## Decision summary

| Scanner | First research choice | Independent check | Main obstacle |
|---|---|---|---|
| Crop | Three tomato labels and an explicit other class from a pinned PlantVillage subset | PlantDoc stress probe, followed by field collections in India | Different cameras, backgrounds and unrepresented diseases |
| Skin | PAD-UFES-20 for a six-lesion research task | A new matched clinical cohort in India | Clinical review, rare labels and population shift |
| Oral | Resolve rights and patient grouping on Indian phone images first | Separate site with a compatible endpoint | Unclear patient groups, consent scope and reference diagnoses |
| Reptile | Licensed, observation-grouped, regionally reviewed wildlife records | Held-out observers and regions with lookalikes | Per-photo rights, taxonomy and photographer leakage |

[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.en) allows commercial reuse under conditions including credit and noting modifications. [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/deed) also requires compatible licensing for shared adaptations. Verify the authority of the licensor, downstream obligations for data, model weights and examples, and privacy/consent independently before distribution. Public code licenses do not necessarily cover scraped images. No commercial clearance is claimed.

## Crop disease

### Primary pilot · PlantVillage

[Hughes and Salathé data, Mohanty et al. study](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2016.01419/full) · [publisher repository](https://github.com/spMohanty/PlantVillage-Dataset) · [pinned source card](https://huggingface.co/datasets/mohanty/PlantVillage/tree/9e97599868962bd0079b8db4b7f1efa9185fa1e7) · [loader](https://huggingface.co/datasets/mohanty/PlantVillage/blob/9e97599868962bd0079b8db4b7f1efa9185fa1e7/plant_village.py)

- The paper reports 54,306 photos, 14 crops and 38 crop-condition combinations. The pinned color manifests actually list 43,596 train and 10,709 test entries (54,305). The full archive is 2,184,723,441 bytes. Do not multiply counts by including segmented and grayscale siblings.
- The card lists CC BY-SA 3.0. The loader comments express uncertainty about the designation. Restrict this use to internal research pending confirmation of upstream permission for redistribution. Cite Hughes, Salathé and Mohanty. Modifications include selecting color files, grouping negatives, excluding ambiguous groups, resizing and train-only horizontal reflection.
- Useful condition labels, many repeated views and controlled backgrounds. No verified Indian field representation. Visual features such as background color may substitute for disease. A classifier trained on isolated leaves cannot be assumed to generalize to whole plants or mixed infections.
- **Measured** from the pinned publisher split lists and class-specific leaf map. Six source folders supply 6,234 images. Excluded 1 early blight, 989 late blight and 592 healthy because the normalized filename could not be uniquely matched within the class. These exclusions may bias the sample. Retained 4,652. No exact pixel repeats or conflicting components survived as extra rows. This check does not detect every related image.
- Training receives tomato early blight, late blight, healthy and a learned reject class comprising tomato leaf mold, apple scab and healthy potato. These are limited hard negatives, not a general domain detector. Additional out-of-domain evaluation must include non-leaves, screen captures, unseen plants, pests, damaged leaves and adverse lighting.

| Ordered label | Train | Validation | Calibration | Locked source test |
|---|---:|---:|---:|---:|
| early_blight | 552 | 116 | 116 | 215 |
| late_blight | 524 | 112 | 112 | 172 |
| healthy | 543 | 116 | 116 | 224 |
| __unknown__ | 985 | 207 | 211 | 331 |
| Total | 2604 | 551 | 555 | 942 |

Full split SHA-256 `5f123dc34d3c8ca7d58ca062244ad2cfadbc9f6115abe10c27453cb012b5c6d0` on this machine. The [preparer](training/plantvillage.py) uses HTTP byte ranges, a verified ZIP directory, pinned segment hashes and member CRC checks. About 140 MB including metadata and directory versus 2.18 GB. The [split builder](training/data.py) keeps the official test partition separate and unions same-leaf, exact-pixel and near-duplicate links (64-bit difference hash, Hamming distance ≤4) transitively. It removes conflicting clusters, deduplicates identical pixels and reserves roughly 15% of each training label’s groups for validation and another 15% for calibration. The small CPU pilot takes one image per cluster and caps each partition. Do not report the full counts as pilot counts.

### External comparisons

- [Singh et al., PlantDoc](https://github.com/pratikkayal/PlantDoc-Dataset/tree/5467f6012d78d1c446145d5f582da6096f852ae8) reports 2,598 points across 13 plants and up to 17 diseases. Measured 2,579 JPEG/PNG/WebP files including one root asset, 997,022,815 bytes in the tree, 28 labeled parent folders. Tomato early blight 88, late blight 111, generic tomato leaf 63, mosaic 54. Repository CC BY 4.0. Internet-sourced photos with annotator effort, variable framing, possible wrong labels, reused images and uncertain individual rights. Geography unverified. Use only as a provisional source-shift check, no redistribution. [Probe](training/plantdoc.py) selects up to 12 by blob hash per folder, checks bytes, screens against the full retained corpus and drops ambiguous duplicates. Generic tomato leaf is only a proxy for healthy, mosaic is held out as unknown. No plant IDs or expert confirmation. Do not tune on probe results.
- [Sheikh et al., Tomato Leaf and Fruit Disease](https://data.mendeley.com/datasets/swtt5wy2pr/1) · 3,500 field images, seven categories, 8.44 GB raw or 801 MB resized, CC BY 4.0. Bangladesh institution, Indian site not established. Healthy, early and late leaf classes have useful overlap. Inspect CSV for sites, repeated plants, devices, class frequencies and label confirmation. Never mix raw and resized siblings. Prefer as an additional site test after group verification.
- [Gehlot et al., Tomato-Village](https://github.com/mamta-joshi-gehlot/Tomato-Village) · Jodhpur and Jaipur, Rajasthan, real fields. Three variants for single-label, multilabel and detection. Includes local stresses absent from the pilot. [A secondary study](https://pmc.ncbi.nlm.nih.gov/articles/PMC13197080/) describes 14,368 images in a detection context. This is not a verified original classification count. Variant-specific size, class inventory, parent-image mappings, permissions and diagnosis process need confirmation. Prioritize a verified, farm-separated Indian cohort over a larger mixed dataset.

## Oral health

- [Chandrashekar et al., Karnataka oral photographs v2](https://data.mendeley.com/datasets/mhjyrn35p4/2) · CC BY 4.0. Mobile and intraoral cameras from multiple hospitals and colleges with clinician involvement. 165 benign and 158 malignant originals (323 total, two categories). Augmented copies also provided. No healthy control class. Original download bytes not verified. Exclude every augmented derivative. Patient IDs, lesion correspondence, consent and biopsy basis need confirmation. Appropriate only for preliminary feasibility after those checks. Never remap benign lesions to normal.
- [CODE study](https://pmc.ncbi.nlm.nih.gov/articles/PMC13639976/) · [Figshare files](https://doi.org/10.6084/m9.figshare.30550889). Tamil Nadu smartphone collection, 704 participants, 5,566 retained from 5,632, including 5,386 normative and 180 abnormal images. Rich polygon annotations and participant metadata. Particularly relevant for mouth framing, not a general cancer classifier. The public [metadata API](https://api.figshare.com/v2/articles/30550889) listed five versions, approximately 0.91–6.61 GB per archive. Do not combine versions. The license field returned no named license, so verify rights before acquisition. Group all views by participant and hold out sites. Class balance and ambiguous abnormal subtypes require review.
- [Piyarathne et al., Sri Lankan mobile images](https://zenodo.org/records/10664056) · 3,000 images, four expert categories including healthy and potentially malignant disorders. COCO boundaries and patient information. Restricted files, CC BY-NC-ND 4.0 listed. Archive size and balance not verified. Excluded from automated acquisition and commercial plans. Related South Asian populations cannot substitute for independent Indian validation.
- [Rahman histopathology](https://data.mendeley.com/datasets/ftmp4cvtmb/1) · 1,224 microscopy images across two magnifications, two tissue outcomes and CC BY 4.0. Exclude from the camera scanner regardless of file size. The modality differs fundamentally.

Training prerequisite: de-identified patient and site group IDs, clinician-adjudicated endpoint and explicit allowed use. Hold out entire patients and clinics. Start with frozen features and image adequacy, then evaluate sensitivity by site, device and lesion type. No case-level claims from a research notebook.

## Skin conditions

- [Pacheco et al., PAD-UFES-20](https://data.mendeley.com/datasets/zr7vgbcyr2/1) · [study and class table](https://pmc.ncbi.nlm.nih.gov/articles/PMC7479321/) · [package sizing](https://pyhealth.readthedocs.io/en/latest/api/datasets/pyhealth.datasets.PADUFES20Dataset.html). CC BY 4.0, approximately 3.6 GB, 2,298 smartphone images, 1,641 lesions, 1,373 people in Brazil. Six labels with image counts ACK 730, BCC 845, MEL 52, NEV 244, SCC 192 and SEK 235. Bowen’s cases grouped with SCC. The three malignant groups were biopsy confirmed, other labels include clinical consensus. Clinical photographs fit phones better than dermoscopy but this population is not representative of India. Avoid diagnosis-derived fields. Split by patient, check rare-label support, skin tone, device and site subgroups. Independent dermatology review essential.
- [Dasari et al., SkinDis-India v2](https://data.mendeley.com/datasets/r7kdbj2wym/2) · AIIMS and NIT Raipur affiliations, 80.5 MB, CC BY 4.0. Two conditions, psoriasis and vitiligo. Original unique patient/image counts, class balance, collection sites and diagnosis protocol were not documented sufficiently to verify. Augmented siblings present a leakage risk. Requires raw grouping. Its taxonomy cannot evaluate a PAD lesion classifier directly.

Training prerequisite: explicit research authorization, de-identification and patient-separated splits. Compare 160 vs 224 or higher resolution for small lesions. Report subgroup uncertainty and failure cases. Avoid using the legacy nine-label JSON. Mendeley public file metadata requests returned HTTP 403 during local verification. No patient images were acquired.

## Reptile identification

- [SnakeCLEF 2022](https://www.imageclef.org/SnakeCLEF2022) · 318,532 photographs from 187,129 observations, 1,572 species and 208 countries. Approximate download tiers 9, 32 or 110 GB. Heavy tail from five to 6,472 photos. Wild, varied poses, repeated views and observer bias. Verify expert consensus, local species coverage and [individual photo licenses](https://help.inaturalist.org/en/support/solutions/articles/151000175695). Do not infer commercial rights from observation metadata. Prefer attributable CC BY or CC0 images with reviewed taxonomy. Check contest access conditions before use.
- [Indian Snakes v1.0.0](https://zenodo.org/records/4266398) · [repository warning](https://github.com/arjun921/Indian-Snakes-Dataset). 429.1 MB ZIP. Measured 1,776 image files in 13 folders from the tagged repository tree. Green Tree Vine 22 vs Spectacled Cobra 253. The author warns that Google-sourced photos may have copyright restrictions despite an MIT repository license. Folder labels, actual capture locations, duplicates and photographer rights unverified. Exclude from training and distribution.
- [Bakshi, Bangladesh v1](https://data.mendeley.com/datasets/28r5f3vmrp/1) · CC BY 4.0, three species including common krait. Regional relevance but highly selected species only. Public record did not verify total image count, size, class balance, photographer provenance or expert identifications. No unknowns or matched lookalikes established. Exclude until resolved.

Training prerequisite: select a licensed India-relevant subset with enough unique observations for each species, split by observer, observation and locality, hide sensitive location metadata, reserve unseen species and non-snakes. Begin with lightweight embeddings at 224 px. Review confusing pairs with local experts. No handling, venom or safety determination.

## Release criteria and limits

- The legacy checkpoints and all new candidates remain off. Data cards need revision, checksums, attribution, permissible use, collection method, reviewer, exclusions, group counts and split hash.
- Require independently collected examples, task-specific expert review, calibration, abstention coverage, unknown false acceptance, per-class error, confusion matrices, device benchmarks and a separate release decision. Small research samples do not justify public use.
- For each subsequent domain, create a fresh taxonomy and negative pool. Keep authorized sensitive records local, strip identifiers and EXIF, and do not export patient rows, photos or absolute paths to a shared notebook or repository.
