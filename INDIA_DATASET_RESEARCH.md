# Indian datasets for Guardian.AI

1 January 2027 · Research only · [Decisions in JSON](training/india_inventory.json) · [Study design](INDIA_MODEL_ROADMAP.md)

No reviewed Indian study can start fitting today. We verified files for **64 reptile and 9 tomato observations**. **Zero groups are cleared for training or independent evaluation** across all four classifiers. Existing images and earlier results retain their original status. Public availability, a permissive licence or an Indian affiliation cannot establish all of the required facts.

The inventory records 60 sources, releases or leads, including exclusions and repeated searches of the same collection. Each entry carries the original URL or persistent identifier, publisher, location evidence, reported sample and group counts, annotations, camera, capture setting, access, integrity, review status and blockers. Null means unknown. Verified counts concern the new track alone. Licence keys resolve to the terms table in the JSON. No entry grants a role. Counts below are reported by the source unless identified as measured. Do not add site totals across possible duplicate collections.

## Tomato leaves

| Priority | Source and evidence | Decision |
|---|---|---|
| First | [Chettri, Sikkim](https://doi.org/10.17632/4wz7zbk635.1), CC BY 4.0. RGB field photographs in Sikkim. 194 tomato and bell pepper photographs together in 11 folders. The expert spreadsheet describes a **different** set of 168 potato photos in three categories. | Best field enquiry. The producer warns that plant independence is unverified. The [v3 audit](#verified-indian-tomato-archives--29-december-2026) found 82 tomato files. No verified number of plants or confirmed tomato diagnoses. Need original capture blocks and pathology review. |
| Comparator | [Khan et al., Maharashtra](https://doi.org/10.17632/rv3kxfv47y.1), CC BY 4.0. Several phone models across farms. Classified by a Dr Balasaheb Sawant Konkan Krishi Vidyapeeth team in Dapoli. | Leaves photographed against paper. Useful for device and controlled-background comparison if farm links and class evidence arrive. No representative clutter or healthy prevalence established. |
| Additional field lead | [Gehlot et al.](https://doi.org/10.1007/s00530-023-01158-y) and [author repository](https://github.com/mamta-joshi-gehlot/Tomato-Village). Jodhpur and Jaipur, Rajasthan. Leaf miner, spotted wilt and deficiencies are relevant confounders. | [Kaggle copy](https://www.kaggle.com/datasets/mamtag/tomato-village) lists unknown licence. Classification, multilabel and detection variants require an original-to-derivative mapping and explicit permission. Detection totals cannot stand in for independent plants. |
| Quarantined | [Zenodo 25384150](https://doi.org/10.5281/zenodo.25384150) and [23969986](https://doi.org/10.5281/zenodo.23969986), CC BY 4.0. Same Barak Valley collection in Assam. 213 early, 154 late, 459 healthy and 303 miner records, total 1,129 once. | Metadata only. Prior audit found 533 dates outside the stated window. Plant, session, site and date definitions require reconciliation. No new image access, fitting, augmentation, tuning or scoring. Version and concept identifiers are blocked. |
| Excluded | [Waykule](https://www.kaggle.com/datasets/vidyawaykule/real-image-tomato-leaf-disease-dataset) and [Kolar](https://www.kaggle.com/datasets/eshwaranece91/autonomous-tomato-cultivation-dataset-in-kolar) | Waykule is exposed development evidence with unconfirmed capture country. Kolar describes simulated agronomy records. Neither supplies a new Indian photo cohort. |

The [latest Mendeley checks](#indian-tomato-catalogue-recheck--29-december-2026) verified both published file inventories. Individual files returned HTTP 403. Neither archive was downloaded. Neither has a verified independent farm count. The strongest next dataset would include both in-place and paper views of the **same plants** within a single training partition, plus disjoint natural-scene farms. Otherwise camera, cultivar, state and backdrop shift together.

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
- [CODE](https://doi.org/10.6084/m9.figshare.30550889.v5) reports 704 participants. [ORACLES-AI](https://doi.org/10.17605/osf.io/mvtw9) also describes a spoke of the Chennai-led network. Both report CC BY 4.0. See the [follow-up](#clinical-sources) for CODE's site and unresolved permission and overlap checks. A hub address and a copyrighted capture manual cannot grant permission to reuse patient data. [Kaggle lesion copy](https://www.kaggle.com/datasets/mohamedgobara/oral-lesions-malignancy-detection-dataset) is excluded regardless of its software-style licence.

None establishes independent performance for ulcers, gingival conditions, tobacco-related changes or normal appearance. Retain separate anatomical framing and condition tasks. Urgent or persistent lesions need professional assessment. No cancer diagnosis or reassurance from uncertainty.

## Search and use limits

Searched DataCite, Europe PMC, Crossref, original author records, Mendeley Data, Zenodo, Figshare, OSF, GBIF, Kaggle and Hugging Face. [Government data](https://www.data.gov.in/), [ICAR](https://icar.org.in/), [KRISHI](https://krishi.icar.gov.in/) and [ICMR](https://www.icmr.gov.in/) did not yield an additional usable original cohort here. DNS, certificate failures and rate limits constrained parts of the search. Institutional landing pages alone are insufficient. No credentials, terms acceptance, paid access or private uploads were used. This is a search log, not a claim of nonexistence.

[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) requires attribution, licence information and marking changes. [CC0](https://creativecommons.org/publicdomain/zero/1.0/) does not remove privacy obligations. Preserve source credit for both. A dataset licence cannot resolve medical consent, agreement terms or permissions held by third parties. Do not redistribute patient material, raw contributor identities or precise locations. No commercial approval.

## Additional Indian source checks · 25 December 2026

The inventory now records **28** sources, releases or review entries. Some represent different versions or searches of the same collection. No new dataset has received a training or independent-test assignment.

### ICVDD-5

Kapil Chavan's [Zenodo archive](https://doi.org/10.5281/zenodo.16887544) and [metadata release](https://doi.org/10.5281/zenodo.23108603) are versions of one CC BY 4.0 collection. The [paper](https://doi.org/10.1922/comdem.v3i6s.18881) describes 880 original field images across five vegetables and 21 classes. Its abstract describes 6,376 images in an augmentation context. Those cannot be counted as separate originals. The accessible records provide a Kolhapur author affiliation but no verified collection district or farm-to-frame linkage. The first article request returned HTTP 403. The full-text count reconciliation follows below. No inference about origin from its title or author.

Measured from the 171,994-byte public CSV after verifying its publisher MD5 and pinning SHA-256, 870 unique filenames across 21 classes. The ten-record difference from the reported 880 needs explanation. The 147 tomato rows contain 19 early blight, 27 labelled healthy, 48 Fusarium wilt, 27 Septoria leaf spot and 26 potassium deficiency. No late blight label. All 147 names carry the same 20250429 prefix, which is only a filename clue. There are 74 distinct text descriptions, one appearing under multiple tomato labels. Do not use this field as a predictor or proof of expert consensus. Neither 147 plants nor a valid healthy cohort can be inferred.

The [catalogue checker](training/india_icvdd.py) validates public record identity, CC BY 4.0 declarations, byte ranges, archive size and publisher digest. Interrupted downloads append to the last complete range. The file remains in ignored research storage. Only verified archive directories may be compared by name. Matching names alone cannot establish label quality, patient or farm independence or authorize training.

### Additional candidates

- [INDTomatoMSTD](https://doi.org/10.21227/2194-m629) lists CC BY 4.0 and real farms in Sanganer, Amer, Chomu and Bagru, Jaipur, Rajasthan. Healthy and rejected **fruit** photographs cannot establish leaf blight or healthy leaf labels. Multiple transforms also require tracing back to parents.
- [Multi-Crop Disease Dataset](https://doi.org/10.17632/6243z8r6t6.1) lists CC BY 4.0 and more than 23,000 producer-reported images in Chengalpattu, Kanchipuram and Krishnagiri, Tamil Nadu, with 640 px bounding boxes. Banana, chilli, radish, groundnut and cauliflower remain on hold due to [conflicting metadata](#tamil-nadu-multi-crop-export). No tomato targets.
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

## India source review · 28 December 2026

### Tomato evidence

The [Sikkim](https://data.mendeley.com/datasets/4wz7zbk635/1) and [Maharashtra](https://data.mendeley.com/datasets/rv3kxfv47y/1) publication pages confirm CC BY 4.0. Only the Sikkim field collection explicitly covers natural scenes. Its tomato and pepper count is combined. The potato spreadsheet cannot establish tomato diagnoses. Maharashtra uses a paper backdrop. Local requests returned 403. No new copy was acquired.

- [Chavan et al., Tables 1 and 2 and §3.2.1](https://www.comdem.org/index.php/comdem/article/download/18881/12605) confirm the 147 original tomato labels. Table 1 reports 63 healthy okra images, the checked CSV has 53, and the extra ten archived files were in that folder. The remaining 20 counts agree. The paper itself uses both Septoria and Septiria. Keep the raw names and the historical checksum. A field setting is reported but the farm, district, parent and plant links still cannot be established per photograph. No late blight class.
- The [ICAR catalogue](https://www.data.gov.in/catalog/crop-disease-and-pest-image-data) identifies an annotated collection. The catalogue reviewed did not provide verifiable tomato resources. A ministry jurisdiction and a general open-data notice cannot establish the terms or locations of individual images.
- [Hossain et al.](https://data.mendeley.com/datasets/93h9p62kg4/1) report compressed iPhone 11 pictures. The 11 listed counts sum to 2,659, including 204 early, 166 late and 103 labelled healthy. Expert and observational assignments are combined. [Solapure et al.](https://data.mendeley.com/datasets/zfv4jj7855/1) list both blights and healthy, with CC BY-SA 4.0. Neither supplies verified Indian capture geography. Exclude both.
- A bounded [GBIF occurrence search](https://techdocs.gbif.org/en/openapi/v1/occurrence) found zero Indian human observations for each of Phytophthora infestans, Alternaria solani and Alternaria linariae with coordinates, no flagged geospatial issue and still-image media. This describes the query only. An organism record alone could not verify a photographed tomato host, plant group or condition.

The [second](https://doi.org/10.17632/4wz7zbk635.2) and [third](https://doi.org/10.17632/4wz7zbk635.3) Sikkim versions share a concept DOI with the initial collection. DataCite confirms the field region and CC BY 4.0. The v3 landing page returned 403 locally. No plant or class counts transferred between versions.

### Rajasthan field benchmark

The [original article by Gehlot, Saxena and Gandhi](https://doi.org/10.1007/s00530-023-01158-y) and [Nzegha Fountsop et al., Tomato-Village-OD version 1.0.0](https://doi.org/10.5281/zenodo.25513536) must both be credited. The latter explicitly reports original-author permission for **noncommercial research and publication only**, under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). Apply that scope only to the pinned detection release. Keep it out of any commercial pipeline and separate from other unverified copies.

The release reports 1,796 recovered 640 × 640 field images and 21,129 bounding boxes across six categories. These include late blight, leaf miner, three nutrient deficiencies and spotted wilt. The label map also declares early blight and healthy, both unused in training. Ten unboxed frames described as healthy cannot serve as verified healthy controls. Boxes and generated derivatives are not additional plants. The [publisher's split repository](https://github.com/arnauldnzegha/multilabel-iterative-stratification-od) describes perceptual grouping before augmentation. Farm and session identity still need confirmation. Treat all published partitions as exposed development material. No inference, fitting or evaluation is authorized.

The [local audit](training/india_tomato_village.py) verified 322,581,693 bytes against the publisher MD5 and pinned SHA-256 `b00257a1cc35d61ea277e40acb67562ce891cec108c38cb68eb3babe870b9966`. The archive contains 1,796 source entries. These are resized files, not verified originals or plant identities. The assignments matched all filenames (1,244 training, 293 validation, 259 test). None of 1,707 publisher perceptual groups crossed partitions. Of these, 78 contained multiple files. The separate leakage report from the publisher's code and a per-image hash manifest were absent. The earlier split's overlap remains unverified here.

Only training images and labels were read inside the archive. All 1,244 training byte hashes were distinct. COCO and YOLO category counts agreed per frame and the totals matched the assignment file, with 14,790 training boxes. This checks consistency, not geometric or diagnostic accuracy. Across training, 628 frames have a single annotated condition, 606 have multiple and ten have none.

| Training annotation | Boxes | Frames including this label | Frames with only this label |
|---|---:|---:|---:|
| Leaf miner | 9,884 | 1,136 | 535 |
| Spotted wilt virus | 2,858 | 423 | 71 |
| Magnesium deficiency | 1,440 | 288 | 12 |
| Late blight | 354 | 92 | 8 |
| Nitrogen deficiency | 153 | 47 | 1 |
| Potassium deficiency | 101 | 20 | 1 |
| Early blight | 0 | 0 | 0 |
| Healthy | 0 | 0 | 0 |

Of 92 frames with late blight, 83 also have leaf miner. Leaf miner occurs in 1,136 of all 1,244 training frames, so this overlap alone cannot establish a shortcut. Seven of the eight late-blight-only filenames start with `Jaipur_Pots` (422 of 1,244 overall). The remaining one has a timestamp (761 of 1,244 overall). The `Jodhpur_Land` prefix accounts for 18 mixed late-blight frames among 60 total training frames. File naming cannot verify actual farm, crop setting, session or plant. Restricting this source to single labels would leave very little evidence and concentrate it in one naming pattern.

The split table contains 1,084 exact timestamp-shaped names. Of 201 adjacent same-day pairs at most two seconds apart, 87 cross published partitions. At five seconds that rises to 291 of 623. These are clues for grouping review, not proof of shared plants. No validation or test annotation files were opened. No independent groups qualify.

### New reptile observations

Two searches of [GBIF iNaturalist](https://www.gbif.org/dataset/50c9509d-22c7-4a22-a47d-8c48425ef4a7) reviewed 2,475 records. Of 261 metadata passes, seven matched a previous record or photo and a further 246 matched a contributor. Eight more originals passed live checks, decode and duplicate screening. Their 8,643,231 original bytes were processed in memory. The private QC copies total 932,787 bytes. The photos and records each had five CC BY 4.0 and three CC0 licences. The [inventory](training/india_inventory.json) records file-set digests and aggregate counts.

| Additional taxon | GBIF key | Original photographs |
|---|---:|---:|
| Calotes versicolor | 9125207 | 1 |
| Craspedocephalus gramineus | 8425029 | 2 |
| Eutropis carinata | 2460829 | 1 |
| Hemidactylus frenatus | 9537238 | 1 |
| Indotyphlops braminus | 9357542 | 2 |
| Rhabdophis plumbicolor | 11133187 | 1 |

All six snapshots together contain 49 different GBIF records, account tokens, recorded observer groups, creator tokens and pixel hashes, across 16 species and 16 states or union territories. Total original bytes checked across intakes are 72,314,346. The photos carry 39 BY and ten CC0 licences. Rechecking the saved medium JPEGs against each other and the historical pools found no exact or dHash matches at the current threshold. Original files were streamed at intake. They have not all been downloaded again. Two records from Assam are wildlife observations unrelated to the Barak Valley crop quarantine.

In a separate first-page check all 22 metadata passes for Echis carinatus overlapped contributors. All 98 Python molurus records failed the uncertainty check. Avoid resolving obscured locations. No independent animal count, taxonomic adjudication or safety judgement follows. Three common kraits versus one common wolf snake still cannot support a lookalike experiment. Seek new contributors from an independent collection.

Require an explicit taxonomy review for the [Calotes versicolor complex](https://doi.org/10.3897/vz.71.e62787) and [peninsular pit vipers](https://doi.org/10.3897/vz.71.e66239). Retain the GBIF keys with the original observations. A range check alone cannot relabel a photograph or establish an expert species determination.

The [India Biodiversity Portal publication-grade catalogue](https://doi.org/10.15468/rs5upd) provided 385 distinct observations and 385 listed images across eight priority species through GBIF. Record licences were 384 BY and one CC0. The individual media entries supplied no licence or creator. None of the 385 supplied the state field, coordinate uncertainty or live status required for intake. The [metadata review](training/india_ibp.py) checks each independently and never follows a photo link. Zero IBP photographs acquired. This source remains separate from the 49 verified iNaturalist files.

### Clinical sources

[DermaCon-IN, NeurIPS 2025](https://papers.nips.cc/paper_files/paper/2025/hash/a2c548b2ed3141400d86a235eaa6fad0-Abstract-Datasets_and_Benchmarks_Track.html) reports 5,450 images, 2,993 patients and 245 diagnoses. The [earlier methods and ethics statement](https://arxiv.org/html/2506.06099v1) describes three hospitals and regional clinics in North Karnataka, multiple smartphone cameras, clinical review, informed consent and Fitzpatrick and Monk ratings. Its earlier count of 254 diagnoses needs reconciliation with the actual release. Patient residence and capture site are separate facts. The [schema](https://github.com/shan4035/DermaCon-IN-code/blob/main/Metadata_schema.md) lists Subject_ID and an 80/20 split. Confirm the site, encounter and sequence codes, previous exposure and a separate Indian evaluation site before any proposal.

The [DataCite record](https://api.datacite.org/dois/10.7910/dvn/w7ouzm) lists CC BY-NC-SA 4.0 and 25 size values totalling 5,006,860,042 bytes. This includes non-image material. The authors describe academic use with background verification. Harvard Dataverse returned 403 locally. No clinical files, credentials or alternate copies used. No commercial use. A custodian would need to confirm eligibility, study terms and consent scope before local access.

The [CODE paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC13639976/) identifies the collection spoke as KSR Institute of Dental Science and Research in Tiruchengode, Tamil Nadu. It reports 704 participants, 5,632 acquired photos and 5,566 retained. Of these 5,386 were normative and 180 grouped multiple types of abnormal findings. Standardized mobile imaging used three Android models. Consent included guardian procedures for minors. This strongly imbalanced source is relevant to framing and quality research. Do not pool the abnormal category as one diagnosis. Reconcile SMITA participants across camera-view and condition studies. The [v5 catalogue](https://doi.org/10.6084/m9.figshare.30550889.v5) lists five files totalling 17,313,107,138 bytes. Its version API returned null licence fields during this check. Reconcile the reported BY terms with release-specific permission before access. No clinical files acquired.

## Indian snake and lizard intake · 28 December 2026

### Additional iNaturalist observations

A repeat check for common krait, common wolf snake and saw-scaled viper found 34, 35 and 22 qualifying metadata rows respectively. All had prior contributor links. The 94, 113 and 101 rows searched included repeat observations. These counts overlap older searches. Keep earlier studies and every known contributor out of the new intake.

[GBIF Squamata](https://www.gbif.org/species/11592253) returned 13,240 Indian human observations with coordinates, the geospatial issue filter, still images and CC BY 4.0 or CC0 occurrence records. GBIF places the group at class rank in this taxonomy. Cross-checking Naja naja and Calotes versicolor confirmed their shared key. The search covered 9,508 [iNaturalist](https://www.gbif.org/dataset/50c9509d-22c7-4a22-a47d-8c48425ef4a7) and 3,426 [India Biodiversity Portal](https://doi.org/10.15468/rs5upd) occurrences and 306 from seven other datasets. These are changing catalogue totals. They include previously seen material and give no photo permissions by themselves.

The [expanded search](training/india_wildlife.py) checked 13 additional named taxa from the Indian catalogue, requiring the exact accepted species key and lineage. Of 1,264 rows examined across these taxa, 291 met the metadata checks and 282 were excluded for contributor overlap. Nine new original JPEGs passed live rechecks and duplicate screening. Total original size was 13,271,175 bytes. Only the private credits and 1,043,779 bytes of medium QC images were retained. Seven images are CC BY 4.0 and two CC0. Record licences have the same totals. Karnataka contributed five, Kerala two and Tamil Nadu two.

| Reported species | GBIF key | Additional photos |
|---|---:|---:|
| Craspedocephalus malabaricus | 9370234 | 3 |
| Craspedocephalus anamallensis | 11461362 | 2 |
| Hypnale hypnale | 2443917 | 1 |
| Draco dussumieri | 5226166 | 1 |
| Hemidactylus parvimaculatus | 5843310 | 2 |

Across all seven QC snapshots there are **58 original checks, 21 reported species and 16 states or union territories**. The 85,585,521 original bytes were streamed at intake. The photographs have 46 BY and 12 CC0 licences. Rechecking the saved QC images showed 58 distinct observation, creator, account, recorded observer and decoded pixel identifiers, without dHash conflicts at the existing threshold. A unique account does not establish animal identity or independent sampling. No validated groups or eligible experiments. Check the closely related pit vipers with a regional expert before considering any species list. No image supports an approach or handling recommendation.

### Additional occurrence catalogues

The [catalogue audit](training/india_reptile_catalogues.py) checked all 306 additional occurrences and 317 listed images. None supplied an explicit live status. None listed an accepted photo licence and a creator together. No photo was downloaded from these sources. A metadata match indicates a named file and declared checksum. The file itself has not been verified.

| GBIF source | Records / listed images | Evidence and decision |
|---|---:|---|
| [India Roadkill Monitoring Project](https://doi.org/10.15468/vbd39p) | 229 / 229 | CC BY occurrence data. Exclude mortality imagery from live animal identification. |
| [Roadkill](https://doi.org/10.15468/ejb47y) | 43 / 43 | CC BY occurrence data. No observer field. Exclude mortality imagery. |
| [NABU naturgucker](https://doi.org/10.15468/uc1apo) | 19 / 28 | CC BY occurrence data. Copyright pointers require per-image confirmation. No image permissions established. |
| [Nature Conservation Foundation, Valparai and Anamalai](https://doi.org/10.15468/9cs5sz) | 7 / 9 | Tamil Nadu. [2015–18 archive](https://doi.org/10.5281/zenodo.7008315), 13,226,632 linked bytes. Three notes contain potential mortality terms. Multiple photos can belong to one observation. |
| [Nature Conservation Foundation, Sakleshpura](https://doi.org/10.15468/bjaq7f) | 4 / 4 | Karnataka. [2022–24 archive](https://doi.org/10.5281/zenodo.13340613), 14,522,688 linked bytes. One possible mortality note and one synonym. Includes two reported Malabar pit viper observations. |
| [Nature Conservation Foundation, Western Ghats](https://doi.org/10.15468/yv8qss) | 3 / 3 | [2023–25 archive](https://doi.org/10.5281/zenodo.18910401) and [2025–26 archive](https://doi.org/10.5281/zenodo.18923778), 679,619 linked bytes. Monitor and rat snake observations lack an explicit state field. |
| [Rabindra Sarobar survey](https://doi.org/10.15468/8t8cww) | 1 / 1 | Kolkata, West Bengal. [Survey archive](https://doi.org/10.5281/zenodo.8260279), 6,526,223 linked bytes. No observer supplied. The archive uses CC BY despite the CC0 occurrence dataset. |

The five linked releases declare [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). All 17 referenced image names matched the Zenodo manifests, totalling 34,955,162 listed bytes. No accompanying scripts were used. Confirm photo-level credits, wild and living status, location, observer, sequence and species adjudication before considering any acquisition. A missing mortality term is insufficient evidence. Keep the catalogue separate from the nine new originals.

## Indian tomato catalogue recheck · 29 December 2026

The publisher pages and individual file lists now respond for both priority collections. The [local check](training/india_mendeley.py) matched each DOI, open-access and CC BY 4.0 records, collection description, folder hierarchy, file identifier, filename, publisher SHA-256 and size. The first attempts returned HTTP 403. A later check through the same official file endpoints succeeded for both collections. See [the archive audit](#verified-indian-tomato-archives--29-december-2026). See the [inventory](training/india_inventory.json) for the exact digests and version-specific pins.

| Collection | Published archive | Evidence and limits |
|---|---|---|
| [Kishor Chettri et al., Sikkim v3](https://doi.org/10.17632/4wz7zbk635.3) | Sikkim Solanaceae Leaf Image Dataset.zip, 170,561,971 bytes | The v3 reproduction notes confirm 194 tomato and pepper images together in 11 folders. The separate 168 potato images have an expert spreadsheet. Retain the producer's warning about unverified plant independence and image-based condition labels. Do not pool versions. |
| [Saiqa Khan et al., Maharashtra v1](https://doi.org/10.17632/rv3kxfv47y.1) | Real world data.7z, 511,675,277 bytes | Root listing empty. Two nested folders lead to one archive. The paper background is explicitly documented. Camera and farm variety do not establish disjoint groups or a natural backdrop. |

Both catalogue licences are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Retain attribution, licence and change notices. Do not use another host to circumvent access restrictions. Recheck the original digests before inventorying tomato names, parent groups and per-class coverage. Keep the potato spreadsheet separate.

### Additional tomato leads

- [Rajamohanan and Latha, Kerala and Tamil Nadu](https://doi.org/10.48084/etasr.6377) describe phone photographs from agricultural fields and separate public and proprietary data. Healthy versus diseased does not identify blight type. Seek disaggregated originals, usage terms, crop pathology review and farm keys.
- [Sharma et al., Indian Himalayan terrain](https://doi.org/10.1155/jece/2807347) report 1,650 additional field photographs alongside 5,500 Kaggle images. No confirmed location for each field site, separate release or image licence in the abstract. Keep both components outside the study. For both papers, the public abstract was readable through Crossref but the full PDF returned 403 here. Open-access publication alone cannot authorize image reuse.
- [Tiwari and Salgude, D59India](https://www.kaggle.com/datasets/kanishkasalgude/d59india) report 40,238 processed JPGs, 59 classes, 12 crops, about 18,000 augmentation markers, 2,514 files sharing bytes and 47 conflicting wheat labels. The listing is 1,000,088,240 bytes. The authors' CC BY grant applies to compiler metadata. The photographs retain different source terms, including PlantVillage-style material. No verified count of Indian originals or plants. No download.

The [Rajasthan geometry audit](FIELD_RESULTS.md#rajasthan-annotation-scale--29-december-2026) reports training box scale and intersections. Forty-six of the 92 late-blight frames have overlapping annotations for different conditions. Keep the existing noncommercial restrictions.

## Wildlife contributor review · 29 December 2026

[GBIF iNaturalist](https://www.gbif.org/dataset/50c9509d-22c7-4a22-a47d-8c48425ef4a7) supplied records for 19 additional accepted species names. The search checked 785 Indian records. Of 97 passing the metadata screen, 91 shared contributors with the earlier holdings or earlier selections in this intake. The six remaining original JPEGs passed licence, record, decode and duplicate checks. All six records and photos are CC BY 4.0. Original size was 9,012,099 bytes in memory. The six private quality copies total 747,584 bytes. There were two records each from Tamil Nadu and Uttarakhand, one each from Karnataka and Kerala.

| Reported species | GBIF species key | Photos |
|---|---:|---:|
| Ahaetulla borealis | 10893621 | 1 |
| Ahaetulla isabellina | 10797449 | 1 |
| Calliophis nigrescens | 5227092 | 1 |
| Laudakia tuberculata | 2465514 | 2 |
| Ophisops leschenaultii | 2469722 | 1 |

The eight intake folders now account for 64 photos, 26 species names and 16 states or union territories. A total of 94,597,620 original bytes passed through the research checks at intake. There are 52 CC BY 4.0 and 12 CC0 photos. The offline [coverage check](training/india_wildlife_coverage.py) matched every retained QC copy against its expected batch, including group and fingerprint checks against historical collections. There are 47 individual original-file hash and size records. The initial 17 originals have a single aggregate hash and byte count. These records are separate from the retained medium images.

Eleven species have only one image. Fourteen species appear in only one state or union territory, seven in two, three in three, one in five and one in ten. The most numerous species are Fowlea piscator (15) and Ptyas mucosa (8). Three Bungarus caeruleus and one Lycodon aulicus do not allow a reliable comparison. Prioritize new independent observers of existing species over adding more singletons. Do not infer abundance, safety or the number of individual animals from these observations.

A separate live recheck on 29 December repeated the licence and observation checks on the initial 17 and compared original bytes with the batch evidence. All 17 passed, totalling 28,253,481 bytes and matching the earlier SHA-256 over the sorted original digests. This is a repeat of the first intake and adds zero observations. The other 47 were checked against stored receipts locally, including the six originals first fetched this session.

## Maharashtra field photographs and clinical release checks · 29 December 2026

### Sangali and Satara

[Karande and Garg, Real Field Crop Image Dataset](https://doi.org/10.21227/5ytp-dr85) describes three Maharashtra sites in Sangali (publisher spelling) and Satara. The [IEEE DataPort listing](https://ieee-dataport.org/documents/real-field-crop-image-dataset) specifies tomato JPEGs at 764 × 640 and separate folders for originals, automatically created masks and extracted leaves with corresponding names. These representations share a parent. An automatic mask cannot provide a reviewed diagnosis. Keep the grape data, grape splits and algorithm outputs separate.

The publisher lists the tomato ZIP at 151.37 MB and details CSV at 7.52 KB. The DOI lists CC BY 4.0. The publisher requires login and a subscription for dataset files. No file, paid service or subscription was used. Even with legitimate access, first verify which conditions, controls and unique photographed plants are represented. Capture groups and blight subtype counts are unknown. Conditional relevance is high for a paired background study, subject to rights, pathology and group checks. No approved cohort.

### Oral release overlap and clinical privacy

The [CODE v4 DOI](https://doi.org/10.6084/m9.figshare.30550889.v4) describes 503 participants and [v5](https://doi.org/10.6084/m9.figshare.30550889.v5) describes 704. **Do not add these counts.** Using only the [v4](https://api.figshare.com/v2/articles/30550889/versions/4) and [v5](https://api.figshare.com/v2/articles/30550889/versions/5) catalogue responses, the [comparison](training/india_code_versions.py) found four of four older files matching v5 on publisher-reported MD5 and length (10,701,690,962 bytes). V5 lists one additional file of 6,611,416,176 bytes. This flags package reuse. No clinical bytes were inspected and patient overlap cannot be inferred from sizes or checksums.

Both DataCite records state CC BY 4.0. The Figshare licence values were null for both versions. Resolve secondary-use and consent scope with the custodian. [ORACLES-AI](https://doi.org/10.17605/osf.io/mvtw9) again identifies one spoke of the same Chennai-led network. Check clinical sites and patient linkage before proposing any independent population. The [DermaCon-IN v4 DOI](https://doi.org/10.7910/DVN/W7OUZM) continues to state CC BY-NC-SA 4.0 and reports approximately 3,000 patients and 240+ diagnoses. No change to its academic access restriction or earlier taxonomy reconciliation requirement.

## Tomato field catalogue follow-up · 29 December 2026

Checked [DataCite dataset records](https://api.datacite.org/dois?query=titles.title%3A%28tomato%20AND%20%28leaf%20OR%20blight%29%29%20AND%20types.resourceTypeGeneral%3ADataset&page%5Bsize%5D=100) over three pages (100, 100 and 66). Searched titles, descriptions, place fields, creator information and subjects for Indian region names, then separated mentions from collection evidence. Records are discoverable catalogue items, including versions, duplicate deposits and unrelated material. They do not represent 266 independent image cohorts.

The [Dapoli record](https://doi.org/10.17632/rv3kxfv47y.1) still lacks confirmed natural field scenes and grouping. Earlier Barak Valley records remain under the same quarantine. New Delhi in a disease name cannot establish image location. A supplementary [OpenAlex](https://openalex.org/) query scoped to institutions in India found 13 publications without a new verifiable source from the abstract screen. A second query returned HTTP 429. This search was partial. No new image archives, plants, approvals or independent assignments resulted. The next priority remains originals with a pathologist's reference label, Indian capture site, stable farm, plant, session and parent identity, and permission for the intended research.

A separate [Crossref title search](https://api.crossref.org/works?query.title=tomato%20leaf%20disease%20image%20dataset%20field%20India&rows=75) screened 75 results and available abstracts. The [Kerala and Tamil Nadu study](https://doi.org/10.48084/etasr.6377) explicitly describes phone photos taken in agricultural fields, with only healthy and diseased labels. No separately licensed, farm-linked original release or blight subtypes were established. Keep this as the existing lead. Counts across searches overlap.

## Tamil Nadu and field catalogue overlap · 29 December 2026

The [public metadata checker](training/india_tomato_catalogue.py) pins dataset IDs, versions, licence fields, published size and SHA-256 over sorted filename and byte-length pairs. It compares those pairs against the historical PlantVillage colour ZIP directory after verifying the directory checksum. No image downloads, scoring or independent outcomes. A positive match flags potential reuse. Unmatched files may still be resized, renamed or recropped versions.

* [TNAU fields v1](https://www.kaggle.com/datasets/arjunsudheer326/tomato-plant-stages-dataset) reports 250 early vegetative and 250 flowering initiation photos. The complete 1,681,292,273-byte manifest has one README and only 229 and 217 JPEGs respectively. The structured CC BY-NC-SA 4.0 conflicts with CC BY 4.0 in the description. No pathology labels, plant identities or permission decision.
* [Dindigul v5](https://www.kaggle.com/datasets/arjunchristopher/tomato-greenhouse-environment-growth-and-disease) lists CC BY-SA 4.0 and 6,211,214,111 bytes. Its district refers to a digital twin with simulated greenhouse conditions. In the **first 24,000 entries only**, 23,998 are image filenames. 7,304 match PlantVillage by basename and byte count, including 1,000 of 1,000 early blight and 1,905 of 1,909 late blight entries seen. Another 446 match the full TNAU image list. The remainder of the catalogue was unnecessary to establish the overlap risk. No verified Indian capture location for disease photos. Exclude as an independent farm source.
* [GITAM student project](https://github.com/TejasKumar0822/TOMATO-LEAF-DISEASE-DETECTION-) reports nine categories, both blights and healthy included, with Indian farm smartphone photos and Roboflow boxes. The public repository lists a 12,762,059-byte YOLO archive. A university address cannot verify a farm location. No image reuse grant, group manifest or expert evidence found. No archive accessed.
* A [Hugging Face reformat](https://huggingface.co/datasets/InriaXagriscienceFM/tomato_village_kaggle_detection) claims CC BY 4.0 and preserves the original split. [Kaggle upstream](https://www.kaggle.com/datasets/mamtag/tomato-village) v2 lists unknown terms. The [original project](https://github.com/mamta-joshi-gehlot/Tomato-Village) reports sites in Rajasthan. No new independent source or extension of permission follows. Preserve the separate noncommercial scope of the audited detection release.

Run `python -m training.india_tomato_catalogue` with the previously pinned local PlantVillage directory and network access for listing metadata only. A changed or abbreviated page sequence cannot validate the snapshot. Keep the four entries closed.

## Verified Indian tomato archives · 29 December 2026

Both public publisher downloads succeeded on the later check. [Chettri et al. v3](https://doi.org/10.17632/4wz7zbk635.3) and [Khan et al. v1](https://doi.org/10.17632/rv3kxfv47y.1) are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [acquisition tool](training/india_crop_fetch.py) checks public rights, metadata and the source files. Both exact byte lengths and SHA-256 digests match the [published pins](training/india_inventory.json). Local source bytes are unchanged. Only aggregate counts derived by [the QC reader](training/india_tomato_qc.py) are shared.

| Source | Tomato folder counts from the archive | Verified scope |
|---|---|---|
| Sikkim natural field v3 | Early blight 14, late blight 17, healthy 10, mosaic virus 22, target spot 9, Septoria leaf spot 6, bacterial spot 4 | 82 tomato JPEGs, 82 different file hashes, 82 different decoded pixel hashes. Separately 112 pepper and 168 potato entries. |
| Dapoli paper background v1 | Leaf miner 65, Alternaria 20, Alternaria plus leaf miner 17, insect attack 3, physiological disorder 1 | 106 JPEGs, 106 different file hashes, 106 different decoded pixel hashes. No folder for healthy or late blight. |

All 188 tomato entries passed the current minimum dimensions, brightness and contrast screens at both 160 and 224 pixels. These checks cannot establish focus, a clear view, real plant diversity or accurate disease labels. Of the 82 Sikkim photos, 17 had a camera model tag and 17 had a time tag. The equivalent counts were 73 and 73 of 106 in Dapoli. Metadata can be incomplete or edited. Neither a device tag nor a timestamp was treated as a plant, session or farm ID.

Python 3.12.4 and 3.13.13 returned matching source summaries. Across the two collections, 188 decoded images yielded zero shared byte hashes, zero shared pixel hashes and zero cross-source candidate families at dHash distance at most four. Within Sikkim there were no such candidate families. In Maharashtra four families containing ten photos require review, all within folders. A family connects images through a chain of matching pairs. Repeated backgrounds can produce false positives. Cropped or rotated leaf views can escape this screen. Do not silently remove, relabel or assign the ten photos to separate roles.

**Decision** — Sikkim is the strongest acquired natural-field lead for the current task. Only 41 files fall into the three target folders. The 41 other tomato files warrant review for confounding conditions. The [publisher instructions](https://data.mendeley.com/datasets/4wz7zbk635/3) refer to a Tomato_BellPepper_Field_Dataset folder. The verified ZIP uses Tomato_Pepper_Field_Dataset and has the same combined counts. The potato spreadsheet does not validate tomato appearances. Seek image-linked reference assessments and stable farm, plant, parent and session identifiers. Treat uncertain or mixed labels as unresolved. The Dapoli backdrop is controlled and its taxonomy does not align with this task. No verified independent plant groups, eligible training photos, calibration examples or new independent tests in either collection. Archive entries and distinct hashes are not counts of independently captured originals.

## Sikkim capture timing review

[Local metadata analysis](training/india_sikkim_review.py) of the verified [v3 archive](https://doi.org/10.17632/4wz7zbk635.3) found a readable original capture timestamp and camera-model tag for 17 of 82 tomato entries. All 17 share one recorded calendar date and one model tag. For the other 65 this comparison is unavailable. The analysis ignores file modification times. It uses the camera's local clock without assuming its accuracy.

| Maximum separation | Direct pairs with matching model tag | Photos in those pairs | Pairs across different folders |
|---|---:|---:|---:|
| 5 seconds | 2 | 4 | 0 |
| 30 seconds | 7 | 14 | 4 |
| 120 seconds | 26 | 17 | 15 |
| 600 seconds | 91 | 17 | 64 |

The windows overlap. Never sum them. At 30 seconds the seven pairs involve 14 photos even though the original visual hash screen found no close families. Inspect potentially related views together when requesting provenance. Two phones can share a model and unrelated plants can be photographed seconds apart. A plant can also appear over many days. Timing cannot prove duplication, disease, a labelling mistake or an independent plant. Zero identity assignments resulted.

A follow-up author search of DataCite datasets covering tomato with Khan (32 records) and solanaceae with Chettri (4 records) found only the existing concept and version DOIs for the two author groups. Crossref also indexed a [Chettri field study](https://doi.org/10.1007/s10343-026-01430-x) and a [Khan and Narvekar study of natural backgrounds](https://doi.org/10.1016/j.jksuci.2020.09.006). Neither catalogue entry established the exact relationship to the two archives. The first publisher request returned 503 and the second resolved to a linking page. No new image rights, labels or groups inferred from shared authorship.

## Farmer submissions and archive reuse · 30 December 2026

Ran [the public metadata audit](training/india_tomato_sources.py) against the pinned [Digital Green release](https://huggingface.co/datasets/DigiGreen/Crop_Disease_Images/tree/2b18be861bddeb525c83cf2d7e07eb7f649dfed9) and three ZIP central directories. No photographs downloaded. Each of the three listings states CC BY 4.0. Source attribution, licence and change notices apply. A compilation licence alone cannot resolve rights to third-party photography. Local pins cover these metadata bytes only.

**Digital Green, Crop Disease Expert Annotations.** The [card](https://huggingface.co/datasets/DigiGreen/Crop_Disease_Images) describes smallholders' field photos, agronomist reviews and privacy screening. Across all crops 1,026 reviews correspond to 989 photo IDs. Of the 37 IDs reviewed more than once, 28 have a difference in crop or diagnosis set after ignoring diagnosis order. This indicates differing assessments. No attempt was made to resolve them by vote.

One foreign tomato record was excluded. The other 47 tomato reviews correspond to 46 IDs, including one reviewed twice as healthy. Indian **registrations** cover Bihar 32, Andhra Pradesh 11, Jharkhand 2 and Odisha 1. Two records list early blight alone, two late blight alone, 11 healthy, two mixed blight and 29 other conditions. The issuer records where each submitting farmer is registered. No photo-level capture verification, plant or session linkage. Prioritize this source for an enquiry about anonymous group keys, locations and review criteria. Never infer field prevalence or independence from this table.

**[Pota-Toma-To v1](https://data.mendeley.com/datasets/354fsxwccb/1).** The 68,318,675-byte archive lists 870 JPEG entries across raw and enhanced copies. Each side has 105 tomato early blight, 96 late blight and 110 healthy entries under search-named folders. There are also 124 potato entries on each side. The institution is in India. Image origin, rights and pathology remain unverified. Exclude both representations.

**[TriCrop-Field v5](https://data.mendeley.com/datasets/m4m6j2tjfj/5).** The producer explicitly describes combining field, internet and other source material. The 199,396,470 and 1,816,515,578-byte ZIPs list 9,541 and 9,416 images respectively. Each lists 1,378 tomato healthy leaf, 1,617 Septoria and 673 wilt entries plus fruit folders. The larger ZIP has 57 healthy and 115 Septoria entries matching historical PlantVillage tomato CRC32 and byte length pairs. These weak matches flag likely reuse. They do not establish byte identity. No evidence for treating the remaining files as independent. Keep both archives closed.

## Sikkim version identity and annotation evidence · 30 December 2026

The [version check](training/india_mendeley.py) matched the published manifests of [v1](https://doi.org/10.17632/4wz7zbk635.1), [v2](https://doi.org/10.17632/4wz7zbk635.2) and [v3](https://doi.org/10.17632/4wz7zbk635.3) to **one** file ID, filename, size and SHA-256. All three DOI records specify Sikkim and CC BY 4.0. The verified v3 download suffices. No new photographs or independent sites follow from v1 or v2.

The [publisher preview of Chettri et al.](https://link.springer.com/article/10.1007/s10343-026-01430-x) now resolves. The authors acknowledge field annotation support and farm access in Passi and Dikchu. Their abstract reports 206 expert-annotated field photographs alongside PlantDoc and PlantVillage, while the data availability statement reports no datasets. The archive contains 194 tomato and pepper files together and 168 potato files. The paper provides no verified mapping from its field subset to our 82 tomato files in the available material. Leave every per-photo location below state level, farm identity and annotation decision unresolved.

The [local evidence check](training/india_sikkim_review.py) matched all 82 private worksheet rows to their archive digests and timing peers. There are zero linked capture records and zero submitted pathology records. **All 82 remain pending.** The next useful evidence is a source-backed mapping from each photo digest to anonymous farm, plant, session and parent keys, documented location and original status, and a plant pathologist's reviewed reference including mixed or uncertain cases. Require a separate source for independent testing. No private worksheet or photographs were sent externally.

## Gujarat non-target leaves and Kokrajhar tomato evidence · 30 December 2026

Expanded the public [DataCite description search](https://api.datacite.org/dois?query=types.resourceTypeGeneral%3ADataset%20AND%20descriptions.description%3A%28tomato%20AND%20%28blight%20OR%20%28disease%20AND%20%28leaves%20OR%20leaf%29%29%29%20AND%20%28photos%20OR%20images%20OR%20photographs%20OR%20image%29%29) to tomato symptoms and image terms, with a [second search](https://api.datacite.org/dois?query=types.resourceTypeGeneral%3ADataset%20AND%20%28titles.title%3A%28crop%20OR%20plant%20OR%20tomato%20OR%20vegetable%29%20AND%20descriptions.description%3A%28%28India%20OR%20Indian%29%20AND%20%28disease%20OR%20blight%29%20AND%20%28images%20OR%20photographs%20OR%20photos%29%29%29) for Indian multi-crop material. Retrieved 127 and 36 records, 157 distinct DOI strings after six overlaps. These include version and concept identifiers. [Rai and Singh](https://doi.org/10.5281/zenodo.24195419) and [Nayak](https://doi.org/10.5281/zenodo.25662337) supply derived study materials without new images. No Barak Valley photos were accessed.

The [Kokrajhar paper](https://doi.org/10.1016/j.compeleceng.2023.108995) reports a single tomato farm in Assam from January through April 2021. The study mixes local photos with PlantVillage and uses augmentation. The accessible article text does not identify a permitted standalone release with pre-augmentation counts, expert labels, plant and capture groups. No acquisition. Require source separation and an explicit check against the quarantined collection before any use.

### KhetLeaf v1.0

A. Chaudhari and K. Jani, [KhetLeaf, six crops in Gujarat](https://doi.org/10.5281/zenodo.22937994), Zenodo, 2026, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Related [paper by Chaudhari, Jani and Patel](https://doi.org/10.1109/ICCCNT56998.2023.10307170). GujPlants is the earlier name for this collection. Copyright attribution and change notices apply to the licensed images and metadata. The private archive is unchanged. The following are derived aggregate checks.

The authors describe ordinary field backgrounds in Surat and Sabarkantha, Gujarat, using one Pixel 3a XL model in 2021–22. Labels reflect visible symptoms. They report removing embedded coordinates, resizing 3,320 files to 256 × 256 and retaining 66 at camera resolution. An original resolution does not establish independent plants. No verified farm, plant, session or source-parent keys. The publisher split is stratified by label. Preserve all publisher validation and test images without opening them.

The [private audit](training/india_khetleaf.py) checks publisher permissions on acquisition, the archive length and both digests, then reconciles all 17 folder labels with the class counts and split manifest. The [inventory](training/india_inventory.json) records class counts and hashes. Grouped by crop below.

| Crop | Listed photos | Publisher training photos |
|---|---:|---:|
| Brinjal | 169 | 101 |
| Castor bean | 468 | 279 |
| Cotton | 688 | 411 |
| Indian flat beans | 814 | 486 |
| Long bean | 408 | 244 |
| Okra | 839 | 502 |
| Total | 3,386 | 2,023 |

Brinjal is of particular interest for unsupported plant rejection. An image marked healthy for any of these species must never become a healthy tomato example. The single camera and possible resizing cues could let a classifier learn the source. No split is admitted for training, negative calibration, scoring or independent evaluation. Require original images with verified grouping and comparable devices before inclusion.

The local download matched 344,180,673 bytes, publisher MD5 and recorded SHA-256. All 3,386 membership entries matched the archive with distinct CRC32 and byte-length pairs. In the publisher training portion, 2,023 JPEGs decoded with distinct file and RGB hashes. Four photos formed two possible near-copy families at dHash distance up to four, each confined to one class. All 2,023 passed brightness and contrast checks at 160 and 224 pixels. This cannot verify focus, condition labels, camera diversity or independent plants. No classifier was used. No publisher evaluation photographs were decoded.

## Field source checks · 1 January 2027

### Rajasthan classification subset

The [VMamba-FCS paper](https://www.mdpi.com/2077-0472/16/8/875) describes 4,525 single-label 256 px examples across eight classes derived from [Tomato-Village](https://doi.org/10.1007/s00530-023-01158-y). The authors report a random stratified split into 3,168 training, 453 validation and 904 test files. Treat these as reported file counts only. A random image split leaves farm and plant overlap unresolved. Its three target categories make it a valuable lead, but this is still the Rajasthan collection. No separate independent farm evidence, parent mapping or new rights follow from that publication.

### IARI-TomEBD

[Chug et al.](https://link.springer.com/article/10.1007/s00500-022-07177-7) describe tomato early blight photographs sourced from IARI and separate comparisons on PlantVillage. The public abstract establishes the lead. We could not verify the camera, location of each capture, original counts, reference method, group identifiers, or a separate downloadable image release with reuse terms. No access beyond public metadata and the article preview. Do not infer Delhi from the affiliation or import locations from a similarly named sensor study. No use for training, validation or reserve.

### Tamil Nadu multi-crop export

Prem Kumar E's [Mendeley record](https://data.mendeley.com/datasets/6243z8r6t6/1) describes more than 23,000 images and lists CC BY 4.0. We verified the SHA-256 and size of [data.yaml](https://data.mendeley.com/public-files/datasets/6243z8r6t6/files/e9a1d2b9-ce3e-4933-befd-d97c22695090/file_downloaded) and [the export README](https://data.mendeley.com/public-files/datasets/6243z8r6t6/files/e2a57a4c-ff30-4ee8-b49e-fe17244d43d0/file_downloaded) against publisher metadata. The manifest lists 30 categories, six for chilli, and no tomato class. Its Roboflow licence field reads `Private`. This may describe a workspace setting. Resolve the discrepancy before using any photograph.

The README reports 21,875 resized entries with EXIF orientation removed. The first listing request returned a partial response. Checking each folder's public count header yielded 15,310 training, 4,374 validation and 2,191 test image entries, with equal counts in the corresponding annotation folders. Equal counts cannot establish one-to-one matches, original counts or farm independence. No photo or annotation bodies downloaded. No source permissions inferred from file visibility. See [inventory](training/india_inventory.json) for metadata hashes.

### Assam field studies and GTLD

Debabrat Bharali's [GTLD v1](https://data.mendeley.com/datasets/2bdfjb99k5/1) has a CC BY 4.0 repository record. The publisher file listing contains **seven JPEGs** with seven distinct publisher SHA-256 values and a combined size of 199,275 bytes. The record describes DSLR and mobile photographs in sun and shade, expert sorting and downsizing to 256 × 256. The location of each photo is unverified. A Meghalaya institution and an author match cannot establish capture location or connect a photo to a specific paper. Only the listing was inspected.

The indexed [Golaghat study](https://doi.org/10.26562/irjcs.2026.v1308.01) reports seven categories totalling 7,704 entries and data by request. We verified the citation in Crossref. The publisher PDF did not open in the browser, so the counts and request statement are provisional, from [indexed paper text](https://www.academia.edu/174210494/A_Novel_Lightweight_AlexNet_Convolutional_Neural_Network_for_Tomato_Leaf_Disease_Classification). Its generic blight category cannot establish either target disease.

Table II of the [Golaghat and Sibsagar study](https://ijsrcseit.com/home/article/download/CSEIT2612515/CSEIT2612515#page=6) reports 16 rows totalling 10,000 entries. The first seven match the earlier seven counts exactly. The additional rows include 204 early and 166 late blight entries. The table distinguishes two healthy groups, 151 and 103, as well as two leaf miner groups. The paper describes resizing to 100 × 100 and augmentation. Neither the number of original plants nor the origin of each added row is established. Do not add the two tables together or transfer the GTLD licence to either collection.

A DataCite creator search found the GTLD concept and version. A search for tomato catalogue descriptions mentioning Golaghat, Sibsagar or Sivasagar found no match. Keep both papers on hold pending written rights, original-resolution files, parent and site records, reviewed labels and checks for overlap with prior and quarantined collections. No photograph or restricted material was retrieved from these leads.

### Sikkim example use · 1 January 2027

Verified [version 3](https://doi.org/10.17632/4wz7zbk635.3) via the [DataCite record](https://api.datacite.org/dois/10.17632/4wz7zbk635.3), publisher listing and existing archive digest. The CC BY 4.0 terms allow an attributed [educational comparison](ML_RESULTS.md#sikkim-tomato-comparison--1-january-2027). This uses the same 82 Sikkim files already examined for quality, without task-specific fitting, new images or new independent groups. The inventory's training and test permissions stay empty. No contact or access request needed.
