# Guardian.AI

**ज्ञानेन रक्षणम्** · Protection Through Knowledge

Intelligence That Protects.

Guardian.AI is a local Streamlit preview for health, agriculture and wildlife education. It runs on CPU with no external API key. The landing page, original SVG artwork, animations, image checks and offline assistant work without an internet connection after installation.

See the [Crop Phase 2 results](CROP_PHASE_2_RESULTS.md) before a demo. Crop names and possible causes remain experimental. The optional online mode is limited to consented public crop photos on a verified free project.

## What works

| Module | Available in this branch |
|---|---|
| Oral Health Scanner | Upload or camera, photo quality checks |
| Skin Disease Scanner | Upload or camera, photo quality checks |
| Crop Disease Scanner | Experimental new-photo assessments, optional Gemini for public images, PDF, report chat and separate Sikkim gallery |
| Reptile Scanner | Upload or camera, photo quality checks |
| Guardian Chatbot | English, Hindi and Hinglish offline replies, topic follow-up and photo checks |

**Crop is the only scanner with experimental new-photo inference.** See the [status and measurements](CROP_MODULE_STATUS.md) and [setup](CROP_API_SETUP.md). The [original audit](TECHNICAL_AUDIT.md) found identical two-output weights across the four model files. They are preserved for reference and never loaded by this interface. Image dimensions, brightness and contrast do not establish disease, species or safety. The assistant retrieves short educational answers from a local knowledge base. It cannot interpret images. Seek qualified professional help for health or safety concerns.

## Analyse a crop

Choose **Crop Disease Scanner**, upload a new view or use the camera, then select **Analyse Crop**. Local-only identification is limited. Opt-in Gemini analysis requires an unbilled project and eligible public crop images. The [user guide](CROP_USER_GUIDE.md) covers multiple views, reports and follow-up. No specific disease accuracy has been established.

## Try the crop dataset

Open **Crop Disease Scanner → Dataset examples**, select a photo and click **Check image**. You can also upload an unchanged original tomato JPEG from [Sikkim v3](https://doi.org/10.17632/4wz7zbk635.3). The scanner displays the dataset label next to a prediction from a different image. Photo 01 shows agreement and Photo 02 shows a mistake. Labels agreed on [48 of 82 examples](ML_RESULTS.md#sikkim-tomato-comparison--1-january-2027). This cannot establish a field diagnosis.

The examples are installed locally in the original development workspace. Fresh clones contain code only. See [one-time setup](ML_GUIDE.md#sikkim-examples) to prepare the licensed examples. The running app makes no downloads.

## Run locally

From the project root with Python 3.12 on Windows, use PowerShell.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m crop_scan.assets
.\.venv\Scripts\python.exe -m streamlit run Main.py
```

Open the local URL printed by Streamlit, normally [127.0.0.1:8501](http://127.0.0.1:8501). Installation requires internet or a suitable local wheel cache. The bundled configuration binds to loopback and turns off Streamlit usage statistics. No account, billing setup or API key is needed.

Select **Explore Guardian** to choose a module. The introduction plays once per Streamlit session, includes Skip intro and respects reduced motion. A full browser refresh can start a new session. Camera capture requires browser permission. File upload remains available without it.

## Data handling

Use synthetic or non-sensitive demonstration images. The app processes uploads on the local Streamlit server, limits uploads to 12 MB and checks for a single frame and a maximum of 16 megapixels. The app does not write scans to a database. Optional Gemini analysis sends the displayed re-encoded crop photos to Google only with consent. Free inputs may be reviewed and used to improve products. Discuss and Ask Guardian share text with local chat. Clear chat removes the session conversation and context. The GitHub link opens an external site.

## Development

- `Main.py` handles Streamlit routing, camera, file selection and chat.
- `ui/` contains local SVGs, the Streamlit landing component, CSS, navigation and motion.
- `guardian_local.py` implements photo checks. `guardian_assistant.py` retrieves English, Hindi and Hinglish entries from [the local knowledge base](knowledge/answers.json) and [additional lessons](knowledge/lessons.json). Ask “help” for examples or “source?” after a lesson. The latest recognized reply supports one-step follow-up and language changes. See [coverage and limitations](ASSISTANT_RESEARCH.md). This is a bounded educational tool. It cannot diagnose, prescribe or contact emergency services.
- [ML guide](ML_GUIDE.md) · [Source and licence review](DATASET_RESEARCH.md) · [Measured results and limitations](ML_RESULTS.md) · [Standalone crop notebook](notebooks/Guardian_AI_Crop.ipynb)
- [Field study results](FIELD_RESULTS.md) · [Improved crop notebook](notebooks/Guardian_AI_Crop_Field.ipynb) · [Oral camera views](notebooks/Guardian_AI_Oral_Views.ipynb) · [Skin benchmark](notebooks/Guardian_AI_Skin.ipynb) · [Reptile benchmark](notebooks/Guardian_AI_Reptile.ipynb). Private research only. Keep the independent test closed.
- `guardian_ml/` contains the closed release registry and CPU evaluation tools. `training/` contains separate research programs. No research run enables app inference.
- `python -m unittest discover -s tests -v` runs synthetic tests. Include requirements-ml.txt, onnx and nbformat for runtime and notebook coverage. The progressive recovery test also needs the training dependencies.
- [New studies and pinned Colab links](ML_GUIDE.md#additional-standalone-studies--25-december-2026) · [Matched crop transfer](notebooks/Guardian_AI_Crop_Transfer.ipynb) · [Indian reptiles](notebooks/Guardian_AI_Reptile_India.ipynb) · [Oral image categories](notebooks/Guardian_AI_Oral_Conditions.ipynb) · [Expanded skin cohort](notebooks/Guardian_AI_Skin_Expanded.ipynb) · [Offline assistant evidence](ASSISTANT_RESEARCH.md)
- [Field data audit](DATASET_RESEARCH.md#real-world-sources--25-december-follow-up) · [Reproducible field checks](ML_GUIDE.md#reproducible-field-checks) · [Aggregate decision review](ML_GUIDE.md#aggregate-decision-review)
- [Project context](PROJECT_CONTEXT.md) · [Progress](PROGRESS.md) · [Roadmap](ROADMAP.md) · [Decisions](DECISIONS.md) · [Changelog](CHANGELOG.md)

The short snakebite escalation message follows [WHO guidance](https://www.who.int/teams/control-of-neglected-tropical-diseases/snakebite-envenoming/treatment). The general animal-bite response directs users to medical care following [WHO bite guidance](https://www.who.int/news-room/fact-sheets/detail/animal-bites). Content and classifiers still need domain review.

Designed with purpose. Built for protection.

## Current India research

Work on the four classifiers is limited to verified Indian task data. [Source evidence](INDIA_DATASET_RESEARCH.md), [experimental design](INDIA_MODEL_ROADMAP.md) and [proposed acceptance criteria](MODEL_ACCEPTANCE_CRITERIA.md) describe what is missing. Earlier notebooks remain available for reproducibility. Only the closed Sikkim example comparison returns an estimated label.

The [India notebooks](ML_GUIDE.md#run-all-notebooks-for-the-india-track--25-december-2026) currently run eligibility checks. No training, GPU, private upload or application activation is required for these checks.
