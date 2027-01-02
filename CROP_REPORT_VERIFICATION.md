# Report verification

The [Phase 2 study](CROP_PHASE_2_RESULTS.md) verified 130 real reports plus 17 blocked inputs. The [new ledger](CROP_DISEASE_EVALUATION.csv) joins baseline outcomes after inference. Earlier checks below remain the v1 record.

The [case ledger](CROP_EXTERNAL_TEST_RESULTS.csv) records source, credit, licence, photo identity, publisher crop and condition, provider and model, elapsed times, observation labels, crop, cause, severity, urgency, actions, nutrient guidance, prevention, follow-up, links and review disposition. Empty output fields on rejected images mean no assessment was issued.

## Checks performed

- The responses came from live pixel inference. A separate review used publisher references and visual inspection of the original photographs, without asking Gemini to grade its own output. The 74 PDFs were rendered again from the stored observations. All contained the report ID, time, mode, model, Sanskrit tagline, every section and reference URL after whitespace normalization. All 74 report contexts passed the action, suspected condition, soil, Hindi and Hinglish reply checks.
- Browser downloads on desktop and Android-sized emulation used the on-screen report. The download path never calls a vision service. Rendered pages showed the shield, Hindi text, embedded image with original proportions, footer, section breaks and references. The live two-view check used C007 and a detail crop of the same photograph. These count as one source image. No physical Android camera was tested.
- The source list was reviewed on 2 January 2027. Live HTTP checks returned content for nine pages. The three University of Minnesota pages returned automated-client challenges (HTTP 403) but the published content was readable through the web research tool. All 12 source entries were reviewed. Direct automated access was 9/12. Reachability and content review do not establish the correctness of an individual diagnosis.
- The policy never offered a specific product, fertilizer quantity or pesticide dose in the 74 reports. Automated checks also screened for numeric amounts. Zero such prescriptions does not establish a zero unsupported-recommendation rate. No agronomist has scored the treatment, nutrient or urgency decisions. Mark those measures unavailable. Twelve reports suggested high urgency for extensive visible changes. This is a referral heuristic, without independent severity labels.

## Cases requiring care

| Cases | Finding and consequence |
|---|---|
| C002, C026 | One unparseable response and one unsupported crop. The crop name is withheld. |
| C004, C014 | Source-healthy okra. Holes or edges may coexist with the publisher label. Do not attribute holes to a specific pest. |
| C010, C013, C024 | Multiple leaves with different colours in the same frame. The assistant requests a better view. |
| C011, C017, C024 | Long bean confused with Indian flat bean. All leaf-only candidates in this pair now need additional evidence. |
| C027, C029 | Source-healthy castor with visible colour variation. Visual concern disagreed with the healthy label. |
| C018, C028, C037 | Publisher aphids. A broad plant view could not resolve insect colonies. No aphid confirmation. |
| C052, C054 | Winding tracks support a possible leaf miner explanation. No species identification or pesticide prescription. |
| C055, C059 | Visually related, partly washed-out leaves. Dark marks cannot establish Septoria. Retain both cases and withhold the named cause. |
| C058 | Chilli instead of tomato on a partially framed, strongly lit leaf. Crop-specific tomato advice was therefore missed. |
| M01, M02 | Maize references marked healthy. Mottling or line-like marks were flagged. No nutrient recommendation followed. |

## Source-to-guidance review

- [Kisan Sarathi and KVK access](https://www.pib.gov.in/FactsheetDetails.aspx?Id=150641&lang=8&reg=20) supports local expert referral. [Soil Health Card](https://www.pib.gov.in/PressNoteDetails.aspx?ModuleId=3&NoteId=159690&lang=8&reg=20) supports plot-specific nutrient testing.
- Tamil Nadu Agricultural University supplies comparison signs for [cotton](https://agritech.tnau.ac.in/crop_protection/cotton_diseases/cotton_d6.html), [castor](https://agritech.tnau.ac.in/crop_protection/castor_diseases/castor_d2.html), [brinjal](https://agritech.tnau.ac.in/crop_protection/brinjal_diseases_2.html) and [okra](https://agritech.tnau.ac.in/crop_protection/bhendi_diseases_4.html). The scanner does not transfer chemical instructions from these pages.
- [Early blight](https://extension.umn.edu/agriculture/specialty-crops/vegetable-farming/disease-management/early-blight-in-tomato-and-potato), [late blight](https://extension.umn.edu/agriculture/specialty-crops/vegetable-farming/disease-management/late-blight), [tomato spotting](https://extension.umn.edu/garden-and-home/yard-and-garden/yard-and-garden-problems/tomato-leaf-spot-diseases) and [Penn State scouting](https://extension.psu.edu/scouting-and-identifying-tomato-diseases) support visual comparisons and reducing splash. UC IPM describes [aphids](https://ipm.ucanr.edu/home-and-landscape/aphids/) and [vegetable leafminers](https://ipm.ucanr.edu/home-and-landscape/vegetable-leafminers/). US extension material is limited to general visual and nonchemical principles. Seek local confirmation before field action.
