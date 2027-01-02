# External crop photo checks

2 January 2027 · Educational development evidence · [Case-level observations and failures](CROP_EXTERNAL_TEST_RESULTS.csv)

## Study design

The app used the pixels of each new file. No supervised training, calibration, original H5 inference, Sikkim examples, PlantDoc or protected evaluation files entered this study. The provider saw the re-encoded image and a fixed visual schema. No filename, crop hint, publisher, reference or disease label was supplied. Labels below come from the source collections. They are imperfect references. Distinct files do not establish independent plants, farms, sessions or absence from generic provider pretraining. This study cannot establish a population accuracy or support a reliable independent confidence interval.

| Source and rights | Selection | Use |
|---|---|---|
| [KhetLeaf v1, Chaudhari and Jani](https://doi.org/10.5281/zenodo.22937994), Gujarat, CC BY 4.0 | 51 photos, three per label, from the published training portion of the previously verified archive only | Development comparison on six field crops. Validation and test files remained closed. |
| [Tomato Leaf Dataset, Khan et al.](https://data.mendeley.com/datasets/rv3kxfv47y/1), Maharashtra, CC BY 4.0 | 13 of 106 files. Three per source folder where available and one physiological disorder. | Development check including controlled backgrounds, shadows and small subjects. |
| [Maize Nutrient Deficiency Dataset, Vishnu Khade](https://data.mendeley.com/datasets/34gb2gr7p2/1), Mangsuli and Bedag, CC BY 4.0 | Two each from healthy, magnesium, nitrogen, phosphorus and potassium folders. Publisher listing counts 72, 123, 99, 113 and 56 respectively. Downloaded ten originals and verified all ten SHA-256 values. | Subsequent new-source transfer check with unchanged assessment rules. No inference of a specific mineral deficiency. |
| Existing [Open Images](https://storage.googleapis.com/openimages/web/index.html) development downloads, per-photo CC BY 2.0 links and credits in CSV | 10 files, two each for vehicles, household items, animals, buildings and devices | Local rejection only. These are robustness checks outside the Indian crop sample. |
| Locally generated challenges | 7 inputs | Blank, black, white, blurred, instruction-bearing screenshot, severely compressed and corrupt. |

Photos stayed in ignored local directories. Public crop images were resized and re-encoded for analysis and reports under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). No private photographs, credentials, signed URLs or images are in the CSV. The public-source challenge contains 91 distinct file digests. We identified visibly similar views including C055/C059 and C046/C049. They remain in the file counts. No claim of 50 independently verified plant groups is possible. No locked study results were viewed. The 64 initial photos informed the bean and symptom rules. The ten maize photos are a separate source check. Neither set is a final holdout.

## Crop identification

| Source crop | Files | Correct | Wrong | Withheld | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|
| Brinjal | 9 | 9 | 0 | 0 | 1.000 | 1.000 |
| Castor bean | 9 | 9 | 0 | 0 | 1.000 | 1.000 |
| Cotton | 9 | 9 | 0 | 0 | 1.000 | 1.000 |
| Indian flat bean | 9 | 0 | 0 | 9 | 0 | 0 |
| Long bean | 3 | 0 | 0 | 3 | 0 | 0 |
| Maize | 10 | 10 | 0 | 0 | 1.000 | 1.000 |
| Okra | 12 | 11 | 0 | 1 | .917 | .957 |
| Tomato | 13 | 12 | 1 | 0 | .923 | .960 |
| **Overall** | **74** | **60** | **1** | **13** | **.811 micro** | **.740 macro** |

This is the sparse confusion matrix. The only off-diagonal named prediction was tomato to chilli (C058). Precision was 1 for each of the six correctly predicted crop classes, 0 for chilli and undefined for both withheld bean classes. Macro F1 averages the eight represented reference crops with abstentions as misses. Across 74 cases, 60 correct gives **81.1%**, coverage 61/74 (82.4%), withholding 13/74 (17.6%), and accepted agreement 60/61 (98.4%). The accepted-only rate is inappropriate as a headline accuracy.

Before local reconciliation, cloud output matched 68, missed four and was unavailable or outside scope twice. Three long beans were called Indian flat beans. The app now requests pods for leaf-only views of those two crops. It sacrificed eight correct names to avoid three errors. C002 had an unusable cloud reply and C026 returned a plant outside the list. Offline CLIP alone withheld 74/74 crop names. It is unsuitable as a standalone crop identifier on these leaves.

## Condition evidence

| Source label | Visible concern flagged | No obvious damage | Unclear |
|---|---:|---:|---:|
| Damage or deficiency category | 54 | 0 | 0 |
| Healthy | 9 | 10 | 1 |

This broad comparison treats holes, discoloration or another visible concern as a flag. Agreement was 64/74 (86.5%) including one unclear as a miss. For visible concern, precision was 54/63 and recall 54/54. For no obvious damage, precision was 10/10 and recall 10/20. Macro F1 was .795. Zero source-labelled abnormal images were called visibly undamaged. Nine source-healthy files were flagged. The maize subset matched 10/10 crop labels but only 8/10 broad health labels. Check [case review](CROP_REPORT_VERIFICATION.md) before interpreting these counts.

Only C052 and C054 received a named cause, both possible tomato leaf miner damage, agreeing with two of three single-condition leaf miner references. The third and all three mixed cases were unresolved. **72/74** received no specific cause. Named-cause coverage among 54 abnormal references was **2/54**. No named infectious disease was confirmed. No supported estimate of general disease identification accuracy follows from two agreements.

The remaining source labels comprised three each of cotton Alternaria leaf spot, castor Alternaria blight, tomato Alternaria, brinjal Cercospora, aphids, unspecified fungus, yellow virus, unspecified virus, reddening and unspecified insect attack. There were nine cutworm references, one physiological disorder, eight deficiency references and 20 healthy labels. The CSV retains the source distinctions. A category such as Alternaria cannot by itself confirm early blight.

## Rejection and runtime

- The local path rejected 17/17 challenge inputs, with ten real noncrop photos and the screenshot stopped by domain checks, six failures at decode or quality. Zero of the 74 crop photos failed the quality or domain stages. Distinguish this from the 13 crop-name abstentions. Private faces, food, new photographers and broader adversarial material need separate checks.
- Gemini 3.1 Flash-Lite returned 73 usable structured responses across 74 public crop calls. One invalid or incomplete reply was withheld (1.35%). The corresponding report used local evidence. Median request duration was 4.06 s, mean 4.36 s. Local decode and vision averaged .95 s warm, measured separately. These do not include interactive upload, cold startup, PDF or network retries.
- One in-process check measured about 133 MiB additional resident memory after local inference. This is not a peak memory or release benchmark. Graph sizes were 89,117,001 and 64,504,507 bytes. A verified prompt cache avoids repeated text encoding on matching hardware. The image model runs locally on CPU.
- Additional probe, browser and two-view checks reused public examples and do not increase sample counts. No billing activation or paid provider. Expenditure ₹0 under the owner-confirmed free project. No student, farmer or private submissions were sent.

## Reproduction

The development environment used Python 3.12, the app requirements, the existing ML dependencies, py7zr 1.1.5 and pypdf 6.14.2. Keep the original verified KhetLeaf and Dapoli archives and the licensed Open Images development cache. Run `python -m training.crop_demo_sample` only in a fresh sample destination. Run `python -m training.crop_demo_maize` to verify and acquire the ten additional files. Both commands use ignored paths. Preserve the measured sample.

`python -m training.crop_demo_capture` checks local data only. For a previously authorized free project and the pinned public sample only, the explicit `--public-free-gemini` option permits missing cloud observations. Existing observations are preserved. Provider updates and sampling can change future answers. `python -m training.crop_demo_review` replays real captured observations offline to check reports, matching source file identities first. The replay injects saved responses at the provider boundaries. It is not another live trial. The resulting CSV matched the published snapshot byte for byte. Scenario IDs belong to the benchmark only.
