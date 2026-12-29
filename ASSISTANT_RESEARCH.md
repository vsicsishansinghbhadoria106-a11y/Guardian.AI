# Offline assistant

## Offline educational scope · 29 December 2026

The local assistant covers seven core topics and 18 targeted lessons. All have a short answer and a follow-up in English, Hindi and Hinglish. Type “help” for examples, “source?” after an authored lesson for the reference or “हिंदी में बताइए” for its Hindi wording. Displaying a reference makes no request. Reading an external page requires connectivity. The chatbot does not access images, change files, contact professionals or remember other sessions.

Try “Mere tomato ke patte peele ho rahe hain, kya karu?” followed by “Neeche wale” or “Iska organic treatment kya hai?”. The first answer asks about the pattern. A treatment request explains why a remedy cannot be selected and points to the Kisan Call Centre. Other examples include “My gums bleed when I brush”, “तिल का रंग बदल रहा है” and “घर में साँप है”. Clear chat removes the session conversation and photo-check context.

### Knowledge and limits

- Oral guidance covers [brushing](https://www.nhs.uk/live-well/healthy-teeth-and-gums/how-to-keep-your-teeth-clean/), [gum bleeding](https://www.nhs.uk/conditions/gum-disease/), [mouth ulcers](https://www.nhs.uk/conditions/mouth-ulcers/) and [tooth pain](https://www.nhs.uk/symptoms/toothache/).
- Skin guidance covers [sun protection](https://www.who.int/news-room/fact-sheets/detail/ultraviolet-radiation), [mole changes](https://www.nhs.uk/conditions/moles/), [spreading rashes](https://www.nhs.uk/conditions/hives/) and [itching](https://www.nhs.uk/conditions/itchy-skin/).
- Tomato examples use Tamil Nadu Agricultural University's field descriptions of [early blight](https://agritech.tnau.ac.in/crop_protection/tomato_diseases_2.html), [late blight](https://agritech.tnau.ac.in/crop_protection/tomato_diseases_8.html), [wilt](https://agritech.tnau.ac.in/crop_protection/tomato_diseases_3.html), [Septoria](https://agritech.tnau.ac.in/crop_protection/tomato_diseases_4.html) and [other yellow markings](https://agritech.tnau.ac.in/crop_protection/tomato_diseases_10.html). The [Kisan Call Centre](https://agritech.tnau.ac.in/kisan/kisan.html) is an Indian advisory referral. No treatment selection or image inference. No university photos used.
- [WHO snakebite prevention](https://www.who.int/news-room/questions-and-answers/item/snakebite-envenoming) informs night precautions and home safety. Keep away from reptiles regardless of appearance.

The [router](guardian_assistant.py) maps synonyms and transliterations to subject and action concepts, then serves authored text. Known words are kept. A small deletion index retrieves candidates for single edits or adjacent letter swaps in longer words. Ambiguous corrections are ignored. An explicit prior reply is the only conversational state. Short context can carry a question across a language change, but a new unsupported answer ends the chain. The backend does not retain prompts or download embedding weights. This approach covers a limited set of meanings and vocabulary. It can still misunderstand negation, unusual word order, code switching or competing intents. No clinical, translation or wildlife expert has independently approved the answers.

### Development checks

[The test set](tests/chat_cases.txt) contains 196 sets of three distinct language prompts. Each has an expected lesson, detail level and language. [The scorer](tests/test_chat_cases.py) compares the entire answer against its expected authored entry. The first run had 69 mismatches, including a missed bleeding report and unrelated storage instructions. The next had two language or phrasing misses. After corrections all 384 educational, 72 emergency, 48 scope or clarification and 84 unrelated cases matched the designated response. These are regression examples used in development. Their match rate cannot establish safety or answer correctness for new users. Independent subject and language review remains outstanding.

[Conversation tests](tests/test_chat_conversations.py) cover cross-language follow-up, rejection and reset, spelling, citations, new urgent reports and a real Streamlit test session. Run `python -m unittest discover -s tests -v` in the test environment. Run `python -m training.benchmark_chat` for the local measurements. psutil is only needed for measurement.

| Python | Import + first reply ms | Median ms | p95 ms | Import RSS increase MiB | Sampled process MiB |
|---|---:|---:|---:|---:|---:|
| 3.12.4 | 58.533 | 0.1811 | 0.3992 | 1.03 | 26.34 |
| 3.13.13 | 37.133 | 0.1598 | 0.3179 | 1.07 | 25.81 |

Each process made 2,940 warm calls in five seeded shuffles on the AMD A4-7210 laptop. This measures reply generation without UI rendering or Python startup. Resident memory was sampled every 100 calls and included the test harness and prompts. Increases including fixtures were 9.18 MiB and 8.48 MiB respectively. Brief peaks can be missed.

## Previous design · 25 December 2026

[Guardian's reply engine](guardian_assistant.py) reads the existing topic book and [four additional lessons](knowledge/lessons.json). Each entry carries its own source and initial and follow-up text in English, Hindi and Hinglish. The new retrieval step maps terms to an action and a subject, so a water-rinsing question can be distinguished from a generic oral-care prompt. A short follow-up can reuse the last recognized assistant response. A new subject, unrelated query or question about diagnosis must not inherit the older lesson.

The reviewed topics cover [brushing and rinsing](https://www.nhs.uk/live-well/healthy-teeth-and-gums/how-to-keep-your-teeth-clean/), [skin photo comparisons](https://www.aad.org/public/fad/digital-health/taking-pictures-skin), [plant patterns for an extension specialist](https://plantpath.wsu.edu/diagnostic-clinic/submit-a-sample/) and [keeping distance during possible snake encounters](https://www.who.int/teams/control-of-neglected-tropical-diseases/snakebite-envenoming/treatment). Suspected bite routing and scope limits precede topic selection. No model prediction is interpreted. No chat data, images or prompts leave the laptop.

For this small collection the concept sets provide explicit multilingual meaning without a model download. A sparse character n-gram index could recover misspellings, but a high string match on a medicine or animal name would be insufficient to establish user intent. A multilingual sentence encoder would require local model weights, tokenizer and runtime, licence review, and a separate evaluation against confusing negatives, transliteration and emergency prompts. Keep candidate ranking distinct from the safety rules. Until there are enough reviewed paraphrases to measure unsupported-answer errors, avoid approximate matches that guess an answer. This is a bounded retriever, without neural semantic search. It can miss different wording and its unrelated-term list can miss or overblock requests.

The [new tests](tests/test_contextual_retrieval.py) check 12 language and topic combinations, cross-language follow-ups, unrelated prompts and urgent overrides. A follow-up regression covers “a bit more”, “साँप ने डँस लिया” and “saap ne dass liya”. The final local backend took 0.627 seconds for 10,000 repeated warm calls on “should I rinse after brushing?” (about 0.063 ms each, excluding UI and startup). This timing does not assess language accuracy or represent general latency. Review translated text with fluent speakers and domain experts before broader use.

## Switching the language of the last answer

[Regression cases](tests/test_language_requests.py) exercise every initial and detailed answer, switching from English to Hindi to Hinglish and back. Requests such as “हिंदी में बताइए” select the corresponding text of the last recognized assistant reply. The same rule covers both emergency messages. A new question is handled using its actual topic and requested language. A previous user message, an arbitrary string and an unrecognized answer cannot supply text to translate. No extra history or external translation service is used.

Before this change, “how many plants per acre” could trigger a lesson about affected plants. Explicit crop spacing, seed rates and cooking terms now fall outside those lessons. These cases are targeted regression checks. They do not measure general language comprehension. The earlier 10,000-call measurement predates the language switch.

## Emergency routing · 29 December 2026

The [local safety rules](guardian_safety.py) run before ordinary educational retrieval. For suspected snakebite, move away, minimize movement and get immediate hospital help. Do not wait for a picture. Keep mammal wound guidance distinct. Wording follows [WHO snakebite guidance](https://www.who.int/teams/control-of-neglected-tropical-diseases/snakebite-envenoming/treatment), [India's National Rabies Control Programme](https://rabiesfreeindia.mohfw.gov.in/faq) and [WHO rabies guidance](https://www.who.int/news-room/fact-sheets/detail/rabies). The number 112 is published by [Kerala Police](https://keralapolice.gov.in/emergency-response-support-system) and [Delhi Police](https://delhipolice.gov.in/). The app cannot call emergency services.

Additional warning signs draw on [airway emergencies](https://www.nhs.uk/conditions/anaphylaxis/), [dental swelling](https://www.nhs.uk/symptoms/toothache/), [severe bleeding](https://www.sja.org.uk/first-aid-advice/severe-bleeding/) and [rash warnings](https://medlineplus.gov/ency/article/003220.htm). Use Indian emergency services in India. Static rules cannot reliably interpret negation, complex histories or every phrasing. They are no substitute for professional assessment. Some official pages failed TLS validation or returned errors during research. No certificate check was disabled. The linked pages were accessible.
