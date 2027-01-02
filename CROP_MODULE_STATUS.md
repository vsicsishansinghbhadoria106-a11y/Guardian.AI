# Crop Disease and Health Scanner

2 January 2027 · [Development branch](https://github.com/vsicsishansinghbhadoria106-a11y/Guardian.AI/tree/codex/crop-functional-v1) · Local demonstration only

**Working with limitations.** A presenter can upload new photographs, opt in to live analysis of public crop images, inspect evidence and uncertainty, download a matching PDF and ask Guardian follow-ups. Specific disease recognition is experimental. Do not present the prototype as a field diagnosis service.

See [Phase 2 results](CROP_PHASE_2_RESULTS.md) and [limitations](CROP_REMAINING_LIMITATIONS.md) for the current study. The table below preserves the v1 baseline.

## Phase 1 benchmark

| Capability | Status | Evidence |
|---|---|---|
| New-photo inference | WORKING WITH LIMITATIONS | 74 Indian crop files across eight crops, 73 hybrid reports and one local fallback |
| Automatic crop naming | EXPERIMENTAL | 60 matched, one wrong, 13 withheld. Local names withheld on all 74. |
| Health and causal assessment | EXPERIMENTAL | 64 broad label agreements. Only two named pest suspicions. No proven general disease performance. |
| Offline plant suitability | WORKING WITH LIMITATIONS | 17 rejection challenges blocked. Other subjects and lighting remain uncertain. |
| Verified source and advice routing | WORKING WITH LIMITATIONS | Fixed educational guidance with source links. Expert assessment pending. |
| PDF, chat, reset and gallery | COMPLETED | Real downloads, contextual chat and navigation checked in Chrome at 1366 × 880 and 390 × 844, plus synthetic tests. |
| Physical phone and expert validation | BLOCKED | No physical camera check or independent clinical or farm release evidence in this work. |
| Public release | NOT IMPLEMENTED | No deployment, original model files preserved and production registry unchanged. |

## Engineering record

- Started from `fde1721`, the Sikkim comparison. [a287124](https://github.com/vsicsishansinghbhadoria106-a11y/Guardian.AI/commit/a287124) added verified CPU inference and the consent-gated cloud adapter.
- [930fed5](https://github.com/vsicsishansinghbhadoria106-a11y/Guardian.AI/commit/930fed5) integrated assessments, PDF, local follow-ups and the crop page. [420f562](https://github.com/vsicsishansinghbhadoria106-a11y/Guardian.AI/commit/420f562) corrected session cleanup, repeated submission and server compatibility. [89d573c](https://github.com/vsicsishansinghbhadoria106-a11y/Guardian.AI/commit/89d573c) captured the verification scripts and ledger.
- Complete regression runs passed 275 tests each on Python 3.12.4 and 3.13.13, zero failures or skips. The 12 crop tests passed again on both versions after the session corrections. The installed preview and development dependency checks passed. No shared notebook dependencies changed. The original notebooks and other scanner implementations remained intact.
- Early checks encountered sandbox restrictions on ONNX files, a browser selector that omitted icon text, and a browser start before server readiness. Retested with access to the installed runtime, corrected selectors and a readiness probe. An isolated Streamlit environment with Starlette 1.11.2 also emitted static-file errors. Rebuilt with the tested Starlette 1.3.1 pin and verified the complete browser flow again without those errors.
- No new crop training, Colab request, paid service or main merge. ₹0 expenditure. Preserve the locked evaluation protocol. Next work needs expert review of false symptom flags, improved evidence for disease and testing on unseen plant and farm groups. Remain on crop pending owner review.

[User guide](CROP_USER_GUIDE.md) · [Setup](CROP_API_SETUP.md) · [Architecture](CROP_AI_ARCHITECTURE.md) · [Measurements](CROP_REAL_WORLD_TEST_REPORT.md) · [Case ledger](CROP_EXTERNAL_TEST_RESULTS.csv) · [Report review](CROP_REPORT_VERIFICATION.md) · [Limitations](CROP_KNOWN_LIMITATIONS.md)
