# Indian datasets for Guardian.AI

25 December 2026 · Research only · [Decisions in JSON](training/india_inventory.json) · [Study design](INDIA_MODEL_ROADMAP.md)

No reviewed Indian study can start fitting today. We verified files for **41 reptile and 9 tomato observations**. **Zero groups are cleared for training or independent evaluation** across all four classifiers. Existing images and earlier results retain their original status. Public availability, a permissive licence or an Indian affiliation cannot establish all of the required facts.

The inventory records 28 sources, releases or leads, including excluded records. It does not represent 21 independent datasets. Each entry carries the original URL or persistent identifier, publisher, location evidence, reported sample and group counts, annotations, camera, capture setting, access, integrity, review status and blockers. Null means unknown. Verified counts concern the new track alone. Licence keys resolve to the terms table in the JSON. No entry grants a role. Counts below are reported by the source unless identified as measured. Do not add site totals across possible duplicate collections.

## Tomato leaves

| Priority | Source and evidence | Decision |
|---|---|---|
| First | [Chettri, Sikkim](https://doi.org/10.17632/4wz7zbk635.1), CC BY 4.0. RGB field photographs in Sikkim. 194 tomato and bell pepper photographs together in 11 folders. The expert spreadsheet describes a **different** set of 168 potato photos in three categories. | Best field enquiry. The producer warns that plant independence is unverified. No verified number of tomato plants, confirmed early or late blight cases or healthy controls. Need the tomato-only index, original capture blocks and pathology review. |
| Comparator | [Khan et al., Maharashtra](https://doi.org/10.17632/rv3kxfv47y.1), CC BY 4.0. Several phone models across farms. Classified by a Dr Balasaheb Sawant Konkan Krishi Vidyapeeth team in Dapoli. | Leaves photographed against paper. Useful for device and controlled-background comparison if farm links and class evidence arrive. No representative clutter or healthy prevalence established. |
| Additional field lead | [Gehlot et al.](https://doi.org/10.1007/s00530-023-01158-y) and [author repository](https://github.com/mamta-joshi-gehlot/Tomato-Village). Jodhpur and Jaipur, Rajasthan. Leaf miner, spotted wilt and deficiencies are relevant confounders. | [Kaggle copy](https://www.kaggle.com/datasets/mamtag/tomato-village) lists unknown licence. Classification, multilabel and detection variants require an original-to-derivative mapping and explicit permission. Detection totals cannot stand in for independent plants. |
| Quarantined | [Zenodo 25384150](https://doi.org/10.5281/zenodo.25384150) and [23969986](https://doi.org/10.5281/zenodo.23969986), CC BY 4.0. Same Barak Valley collection in Assam. 213 early, 154 late, 459 healthy and 303 miner records, total 1,129 once. | Metadata only. Prior audit found 533 dates outside the stated window. Plant, session, site and date definitions require reconciliation. No new image access, fitting, augmentation, tuning or scoring. Version and concept identifiers are blocked. |
| Excluded | [Waykule](https://www.kaggle.com/datasets/vidyawaykule/real-image-tomato-leaf-disease-dataset) and [Kolar](https://www.kaggle.com/datasets/eshwaranece91/autonomous-tomato-cultivation-dataset-in-kolar) | Waykule is exposed development evidence with unconfirmed capture country. Kolar describes simulated agronomy records. Neither supplies a new Indian photo cohort. |

Rechecking Mendeley access for Sikkim and Maharashtra hit HTTP 403. Their DOI descriptions were independently retrievable. No access control was bypassed and neither archive was downloaded. Neither has a verified independent farm count. The strongest next dataset would include both in-place and paper views of the **same plants** within a single training partition, plus disjoint natural-scene farms. Otherwise camera, cultivar, state and backdrop shift together.

For each candidate request a non-identifying manifest before imagery. Require farm, plant, parent frame and session linkage, state, broad rural or urban setting, capture month, cultivar, phone tier, light, viewing angle, occlusion, symptom stage, other conditions, acquisition rights and reviewer method. Keep ambiguous healthy labels and mixed disease outside supported truth. Include reviewed unsupported plants, other diseases, non-leaves, device screenshots and low quality captures. Any new photographed negatives must have Indian provenance too. Partition whole farms before deriving crops or augmentations.

## Reptiles

[GBIF research-grade iNaturalist records](https://www.gbif.org/dataset/50c9509d-22c7-4a22-a47d-8c48425ef4a7) were screened using [the private intake utility](training/india_wildlife.py). Two overlapping searches produced 9,399 record inspections, 434 matching metadata events and 417 exclusions by previous or repeated identities. These are query events, not unique animals. The second search filtered record licences upstream. Both required a wild, live human observation, accepted species rank and matching taxon keys, India country code, Indian administrative hierarchy and matching state, coordinates and positive uncertainty at most 5 km. Border uncertainty, aliases, captivity and identification errors still require human review.

**Measured** after SHA-256, decoded pixel and dHash screening against the three historical pools and each other, 17 medium JPEGs, 2,422,919 bytes, 17 account tokens, 17 named observer groups, 17 creators and 17 record IDs. Rechecked all 17 against individual GBIF records. The licence counts were 12 BY and 5 CC0 on the records, 13 BY and 4 CC0 on media. Attribution and the derivative record stay private. A separate [original-file audit](training/india_wildlife_originals.py) rechecked the record and media permissions before streaming **17 original JPEGs, 28,253,481 bytes**. All had a complete content length, decoded successfully, matched their derivative within four dHash bits and passed the historical and internal duplicate screen. Only the QC copies and attribution are retained privately. The inventory records a SHA-256 of the sorted original content hash list. This establishes a local snapshot, not a publisher-signed digest. No individual animal, sequence independence or expert species validation is established.

| Taxon | GBIF accepted species key for retained records | New QC copies |
|---|---:|---:|
| Fowlea piscator, checkered keelback | 2454880 | 10 |
| Ptyas mucosa, Indian rat snake | 5224052 | 3 |
| Naja naja, Indian cobra | 2470351 | 2 |
| Daboia russelii, Russell's viper | 8602156 | 2 |

Rajasthan 4, Telangana 3, Karnataka 3, Maharashtra 2, Goa 2, Tamil Nadu 1, Haryana 1 and Madhya Pradesh 1. No new qualifying copies in this bounded search for common krait (Bungarus caeruleus), common wolf snake (Lycodon aulicus), saw-scaled viper (Echis carinatus), Indian rock python (Python molurus), Bengal monitor (Varanus bengalensis), Indian chameleon (Chamaeleo zeylanicus), banded krait (Bungarus fasciatus) or oriental garden lizard (Calotes versicolor). This says nothing about regional absence. Keep all 17 in intake review. Do not mix them into a test.

The [India Biodiversity Portal listing](https://indiabiodiversity.org/observation/list?speciesGroup=5) returned 403. Two other [snake](https://www.kaggle.com/datasets/adityasharma01/snake-dataset-india) [collections](https://www.kaggle.com/datasets/aishanikaggle/indian-snake) lack verified capture and contributor lineage. The second lists BY-NC-SA. No reuse. Seek original sequences and multiple independent contributors per species. Expert-review cobra versus rat snake, krait versus wolf snake and regional lookalikes, juvenile and obscured examples. Keep unsupported species completely absent from fitting, validation and calibration for a genuinely unseen-species challenge. Always keep distance and avoid handling.

## Skin conditions

[SkinDis-India v2](https://doi.org/10.17632/r7kdbj2wym.2) lists CC BY 4.0, psoriasis and vitiligo and about 80.5 MB. Affiliation with AIIMS and NIT Raipur does not establish the capture site. Augmentations make file counts unreliable. The [Kaggle lead](https://www.kaggle.com/datasets/divypatel2000/indian-skin-disease-dataset) also lacks a verifiable chain of rights. Neither is admitted. No new clinical photos were downloaded.

Require a site statement, unaugmented originals, patient, visit, lesion and sequence linkage, consent for this use, ethics review, diagnostic standard, clinician disagreement resolution and independent clinics. Collect consented skin-tone strata with documented assessment and camera settings. Do not infer skin tone from region. See the [IADVL position statement](https://doi.org/10.4103/idoj.idoj_1250_25) on representativeness and oversight. Psoriasis and vitiligo are enquiry targets only. Include mimics, urgent referrals and unsupported cases under dermatologist review. Rejected melanoma or SCC cannot be labelled healthy. The local three-output Brazilian PAD study is historical. A matching five-output Skin Expanded aggregate was absent in the checked project and local download locations.

## Oral health

- [SMART-OM v1](https://doi.org/10.6084/m9.figshare.31341790.v1) and [primary study](https://doi.org/10.1038/s41597-026-06954-5) confirm recruitment in Ranipet and Chennai, Tamil Nadu. CC BY 4.0. Android and iOS visible-light images, clinician annotation, consent and ethics reported. The paper reports 2,145 normal, 179 variation, 125 OPMD and 20 cancer images from 331 people. Multiple views per person. We verified the pinned directory range in memory, without extracting clinical images. Historical W and R are exposed. See [overlap results](ML_RESULTS.md). Reconcile site, visit and sequence codes before any new work.
- [MeMoSA study](https://doi.org/10.1038/s41597-026-06998-7) identifies separate [Saveetha](https://doi.org/10.64343/memosa.3808) and [JSS](https://doi.org/10.64343/memosa.0477) repositories. Both DOIs resolve. India accounts for **1,305 images** across the two, with 99 cancer, 848 OPMD, 200 benign, 66 DA and 92 NAV entries using the paper’s column labels. Zero in the no-lesion column. Do not use these as healthy controls. Patient and site totals by Indian cohort remain unverified. The paper describes consent, patient-coded filenames, CC BY 4.0 for Indian contributors and a required data-use agreement. No agreement was accepted. Obtain site-specific approval and verify the IND subset without acquiring foreign files.
- [SMITA](https://doi.org/10.5281/zenodo.16899860) reports 2,640 phone images, 356 people, eight views and four groups. Restricted access overrides any inference from metadata. SMART-OM uses SMITA_ID. Treat overlap as unresolved.
- [Karnataka v2](https://doi.org/10.17632/mhjyrn35p4.2) reports 165 benign and 158 malignant originals, mobile and intraoral cameras and separate transformed copies. CC BY 4.0. No verified patient linkage, consent review or reference standard here. Diagnosis cannot be inferred from folders.
- [CODE](https://doi.org/10.6084/m9.figshare.30550889.v5) reports 704 participants. [ORACLES-AI](https://doi.org/10.17605/osf.io/mvtw9) also describes a spoke of the Chennai-led network. Both report CC BY 4.0. Obtain actual site, visit and overlap evidence. A hub address and a copyrighted capture manual cannot grant permission to reuse patient data. [Kaggle lesion copy](https://www.kaggle.com/datasets/mohamedgobara/oral-lesions-malignancy-detection-dataset) is excluded regardless of its software-style licence.

None establishes independent performance for ulcers, gingival conditions, tobacco-related changes or normal appearance. Retain separate anatomical framing and condition tasks. Urgent or persistent lesions need professional assessment. No cancer diagnosis or reassurance from uncertainty.

## Search and use limits

Searched DataCite, Europe PMC, Crossref, original author records, Mendeley Data, Zenodo, Figshare, OSF, GBIF, Kaggle and Hugging Face. [Government data](https://www.data.gov.in/), [ICAR](https://icar.org.in/), [KRISHI](https://krishi.icar.gov.in/) and [ICMR](https://www.icmr.gov.in/) did not yield an additional usable original cohort here. DNS, certificate failures and rate limits constrained parts of the search. Institutional landing pages alone are insufficient. No credentials, terms acceptance, paid access or private uploads were used. This is a search log, not a claim of nonexistence.

[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) requires attribution, licence information and marking changes. [CC0](https://creativecommons.org/publicdomain/zero/1.0/) does not remove privacy obligations. Preserve source credit for both. A dataset licence cannot resolve medical consent, agreement terms or permissions held by third parties. Do not redistribute patient material, raw contributor identities or precise locations. No commercial approval.

## Additional Indian source checks · 25 December 2026

The inventory now records **28** sources, releases or review entries. Some represent different versions or searches of the same collection. No new dataset has received a training or independent-test assignment.

### ICVDD-5

Kapil Chavan's [Zenodo archive](https://doi.org/10.5281/zenodo.16887544) and [metadata release](https://doi.org/10.5281/zenodo.23108603) are versions of one CC BY 4.0 collection. The [paper](https://doi.org/10.1922/comdem.v3i6s.18881) describes 880 original field images across five vegetables and 21 classes. Its abstract describes 6,376 images in an augmentation context. Those cannot be counted as separate originals. The accessible records provide a Kolhapur author affiliation but no verified collection district or farm-to-frame linkage. The article endpoint returned HTTP 403. No inference about origin from its title or author.

Measured from the 171,994-byte public CSV after verifying its publisher MD5 and pinning SHA-256, 870 unique filenames across 21 classes. The ten-record difference from the reported 880 needs explanation. The 147 tomato rows contain 19 early blight, 27 labelled healthy, 48 Fusarium wilt, 27 Septoria leaf spot and 26 potassium deficiency. No late blight label. All 147 names carry the same 20250429 prefix, which is only a filename clue. There are 74 distinct text descriptions, one appearing under multiple tomato labels. Do not use this field as a predictor or proof of expert consensus. Neither 147 plants nor a valid healthy cohort can be inferred.

The [catalogue checker](training/india_icvdd.py) validates public record identity, CC BY 4.0 declarations, byte ranges, archive size and publisher digest. Interrupted downloads append to the last complete range. The file remains in ignored research storage. Only verified archive directories may be compared by name. Matching names alone cannot establish label quality, patient or farm independence or authorize training.

### Additional candidates

- [INDTomatoMSTD](https://doi.org/10.21227/2194-m629) lists CC BY 4.0 and real farms in Sanganer, Amer, Chomu and Bagru, Jaipur, Rajasthan. Healthy and rejected **fruit** photographs cannot establish leaf blight or healthy leaf labels. Multiple transforms also require tracing back to parents.
- [Multi-Crop Disease Dataset](https://doi.org/10.17632/6243z8r6t6.1) lists CC BY 4.0 and more than 23,000 producer-reported images in Chengalpattu, Kanchipuram and Krishnagiri, Tamil Nadu, with 640 px bounding boxes. Banana, chilli, radish, groundnut and cauliflower could contribute to a separate unsupported-crop challenge after original and farm identity review. No tomato targets.
- [Indian erythroderma nail study supplement](https://doi.org/10.6084/m9.figshare.32089777.v1) lists 50 patients and 998 examined nails. The repository offers three supplementary figure documents. There is no verified patient-separated training cohort. No clinical files downloaded.

### Reptile expansion

The first 17 copies above remain unchanged. The expanded search accepts both original.jpg and original.jpeg from the same trusted photo host, with separate observation and media rights checks, a live record recheck, JPEG decoding and duplicate screening. The new intake screened out ambiguous coordinates and unsupported licence variants. The python observations inspected had no qualifying location uncertainty, and are excluded. No effort was made to resolve obscured coordinates.

| Additional GBIF taxon | Copies | GBIF species key |
|---|---:|---:|
| Bungarus caeruleus | 3 | 9133009 |
| Lycodon aulicus | 1 | 8641010 |
| Varanus bengalensis | 3 | 2470669 |
| Chamaeleo zeylanicus | 2 | 2449028 |
| Naja naja | 1 | 2470351 |
| Ptyas mucosa | 5 | 5224052 |
| Fowlea piscator | 5 | 2454880 |
| Dendrelaphis tristis | 2 | 2459373 |
| Ahaetulla oxyrhyncha | 2 | 10688912 |

Measured **24 additional originals**, 35,417,634 bytes streamed in memory. Their medium renditions total 3,358,932 bytes. Records and photos each had 21 BY and three CC0 licences. The four intake snapshots together contain **41 distinct observation IDs, accounts, creators and decoded pixel digests** across 10 species and 14 states or union territories. Total original bytes 63,671,115. Photo licences total 34 BY and seven CC0. The distribution is still skewed towards 15 keelbacks and eight rat snakes. Only one common wolf snake and three common kraits are represented. No independent animal count, temporal coverage, expert-confirmed class set or performance estimate is available. No safety inference is permissible.

## Indian tomato observations and capture-time audit

A separate [India tomato observation review](training/india_tomato_observations.py) examined 46 [GBIF iNaturalist](https://www.gbif.org/dataset/50c9509d-22c7-4a22-a47d-8c48425ef4a7) metadata records of Solanum lycopersicum. 31 passed the record, state, geography, host and licence checks. After excluding 22 reused identities, **nine** distinct observations passed live record, JPEG, original and rendition consistency checks. These are wild observations, with no verified farm, plant identity or leaf-condition annotation. They have no training, negative, healthy or test role.

Originals total 12,737,480 bytes, verified in memory. Eight media licences are CC BY 4.0 and one CC0. Records were seven BY and two CC0. States were Karnataka, Maharashtra and Rajasthan with one each, Kerala, Telangana and Uttarakhand with two each. The nine private QC copies total 1,138,552 bytes. All passed the existing size, brightness and contrast hints. Of 41 reptile QC renditions, 38 passed these hints, one was dark, one low contrast and one below the short-side threshold. The combined 50 renditions had 50 distinct pixel and dHash components at the current tolerance. QC on derivatives cannot establish original photo suitability, animal identity or disease status.

The ICVDD CSV's 147 tomato filenames span 13:05:31 to 16:08:57 on one apparent date. A sensitivity check sorts timestamps and links consecutive records whose gaps do not exceed the chosen interval. These are potential bursts, **not** group IDs. The filename clock, observers, devices and actual plants are unverified.

| Gap in seconds | Connected blocks | Largest block | Blocks with multiple labels |
|---:|---:|---:|---:|
| 5 | 81 | 5 | 21 |
| 10 | 38 | 9 | 23 |
| 30 | 10 | 80 | 7 |
| 60 | 6 | 80 | 5 |
| 300 | 2 | 146 | 1 |

Several labels within a short capture interval could reflect adjacent plants, separate cameras or inconsistent annotations. Do not pick a gap that maximizes a model score. Obtain actual plant and site keys before any split.

## ICVDD archive verified · 25 December 2026

The complete 1,831,054,268-byte RAR matched Zenodo's MD5. SHA-256 is `74d3832ff893ac658f12be8974e51b39e2c93788e28aaa7e979b7d88036dc851`. The [local audit](training/india_icvdd_audit.py) streamed members through bsdtar. No archive path was extracted to disk. No training or evaluation was performed.

- **880 JPEG entries, 875 distinct byte hashes.** All 870 catalogue names matched one file each. Ten additional files were all in Okra_Healthy. Five sets of byte-identical photographs were also in that folder. Two duplicate sets included a catalogued file. Extra entries and repeat sets need separate accounting.
- **147 tomato files** matched the CSV and decoded correctly. All had distinct pixel hashes. No pair was linked at dHash distance four or below. No short side was below 224 px and none exceeded the research pixel limit. Sequences of the same plant can pass these checks.
- **One recorded phone model.** The EXIF model field on all 147 reads realme C15 Qualcomm Edition. There are 123 portrait frames at 1872 × 4160 and 24 landscape frames at 4160 × 1872. No GPS tag was present. These data establish neither a single physical phone nor an Indian farm location.
- The 27 CSV Septoria labels correspond to the folder spelling Septiria. Only whitespace, underscores and case were normalized. This is a naming discrepancy to resolve with the source. The other 120 tomato filenames and labels agree after normalization. No label was changed.

Keep this collection out of all task roles. The original-file audit resolves the count discrepancy, but the actual capture region, plant keys, original-to-derivative lineage and reviewer decisions still need evidence. A separate Indian late blight source is essential.
