# Crop model comparison · 2 January 2027

## Same public development photos

The 20-photo paired pilot used the same pinned public files and original Phase 2 prompt for each service. A schema with deeply nested enums initially exceeded the provider's decoding limit. The pilot used a smaller schema, with local validation. The later development schema constrains additional short fields remotely too. Do not pool the pilot and development results. Provider sampling may vary.

| Pilot on 20 | Valid readings | Crop matches after safeguards | Health matches | False concerns | False reassurance | Supported named matches | Mean API time |
|---|---:|---:|---:|---:|---:|---:|---:|
| Gemini 3.1 Flash-Lite | 11 | 7 | 10 | 1 | 0 | 0/6 | 3.36 s |
| Gemini 3.5 Flash-Lite | 15 | 9 | 12 | 2 | 1 | 0/6 | 4.06 s |

Nine 3.1 replies failed validation. Three 3.5 replies failed validation and two calls were unavailable. This comparison used a single structured pass and the policy at the time of the pilot. Under the final policy, explicit no-damage assessments require corroboration. The pilot informs reader selection only. The overlap is too small to establish superiority for disease recognition.

| Development on 74 | Correct crop | Wrong crop | No crop | Broad health matches | Healthy flagged | False reassurance | Named match | Mean summed API time |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Original v1 | 60 | 1 | 13 | 64 | 9 | 0 | 2/24 | 4.36 s |
| Rich observation alone, preliminary policy | 56 | 3 | 15 | 55 | 6 | 2 | 1/24 | 5.75 s |
| Plus blind detail, before identity fallback | 56 | 3 | 15 | 52 | 2 | 0 | 1/24 | 9.48 s |
| Plus conditional v1 identification | 60 | 1 | 13 | 55 | 2 | 0 | 1/24 | 11.52 s |

The original identity reader recovered information lost by the richer prompt. The second reading reduced false concerns and withheld both apparent false reassurances at the cost of additional abstentions and time. These are development choices. Agreement on named causes fell. Retain the baseline code and evidence and keep the scanner experimental. Two readings from the same provider can share errors.

## CPU alternatives

- [Xenova CLIP ViT-B/32](https://huggingface.co/Xenova/clip-vit-base-patch32), MIT-labelled conversion, 224 px RGB bicubic centre crop, CLIP normalization, fixed 512-dimensional prompt bank, two CPU threads. Each of 33 crops has leaf, farm and diseased-leaf prompts, alongside distractors. Raw best crop matched 11/74. Margins ranged from 0.00010 to 0.01859 with median 0.00417. No name cleared 0.022. Lowering that gate would expose weak raw retrieval. On **24 other** publisher-training images, centre fit and aspect-preserving padding each matched 2/24 raw and accepted 0/24. This was a framing check, without tuning.
- [Fasal Doctor EfficientNet-B0](https://huggingface.co/ai-journey-india/fasal-doctor-efficientnet-b0), v0.1.0, PlantVillage, CC BY-SA 3.0. Keep credits and share-alike obligations on derivatives. The author reports substantial field degradation on PlantDoc. The [reviewed revision](https://huggingface.co/ai-journey-india/fasal-doctor-efficientnet-b0/tree/ccb74e85c733a5a1c1c199c4a4a9afc0f8006060) supplied an 8,157,371-byte ONNX graph. SHA-256 is pinned in [the probe](training/crop_phase2_offline.py). Raw RGB NCHW 224 px in [0,1], embedded normalization, probability vector checked for 19 outputs. Inference averaged 199 ms per photo with two CPU threads, excluding decode and loading. Mapping each winning class to its host yielded 10/13 tomato and 10/10 maize. **All 51 unsupported photos received a wrong crop**. This closed vocabulary has no reliable rejection. The four crops and their disease labels also miss much of this sample, including miner and nutrient hypotheses. The measurements are host matches only. No weights were committed or enabled.
- The original shared two-output checkpoint remains incompatible with 44 labels. Further supervised adaptation needs reviewed plant, site and session groups, rights and calibration evidence. A transfer notebook trained on the challenge rows would contaminate the comparison. No new training or Colab run is justified.

## Service and rights review

- [Gemini pricing](https://ai.google.dev/gemini-api/docs/pricing) lists free standard inputs and outputs for the two Lite models tested. The owner's project is confirmed unbilled. [Rate limits](https://ai.google.dev/gemini-api/docs/rate-limits) vary by project and model. No guaranteed requests per day or automatic paid fallback. [Terms](https://ai.google.dev/gemini-api/docs/terms) permit free-service data use. Use only shareable public photos with explicit consent. The higher-capacity 3.1 Pro Preview has no standard free input/output tier on the reviewed pricing page.
- [Kindwise](https://www.kindwise.com/faq) distinguishes plant.id identification from health checks and crop.health. The trial offers 100 credits with registration, with paid credit options thereafter. No separate authorized account or ongoing free entitlement was available. No images sent.
- [Pl@ntNet pricing](https://my.plantnet.org/pricing) lists 500 identification queries per day on the free plan. [Terms](https://my.plantnet.org/terms_of_use) include attribution requirements. Its [separate disease and pest tool](https://docs.plantnet.org/en/tutorials/identify-a-disease-or-pest/) is distinct from its botanical identification endpoint. No API key, confirmed target coverage or permission to forward photos to this provider. No accuracy assigned.
- [PlantVillage MobileNet ONNX](https://huggingface.co/onnx-community/mobilenet_v2_1.0_224-plant-disease-identification-ONNX) lacks a sufficiently clear licence and matching field evidence for adoption. No hosted Hugging Face inference or other provider was activated.
