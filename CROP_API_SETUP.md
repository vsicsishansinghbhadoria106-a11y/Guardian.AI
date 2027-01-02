# Crop vision setup

Guardian.AI runs on loopback. The offline path needs no credential. The current Windows checkout already has a prepared environment under `.local/crop-demo` and the verified assets in `.local/crop-clip`. From the project root, the command below starts the local app. Use the [user guide](CROP_USER_GUIDE.md) for the photo workflow.

```powershell
.\.local\crop-demo\Scripts\python.exe -m streamlit run Main.py --server.address 127.0.0.1 --server.port 8518
```

For a new checkout, follow [README](README.md) first. The one-time `python -m crop_scan.assets` request gets approximately 157 MB of fixed weights, tokenizer, font and licence files. Allow extra room for Python packages. The preview verifies downloaded files before use. Leave any mismatches intact for investigation. Do not put a different model at these paths.

## Optional public-image analysis

Only a project with **Free** status, no billing account or automatic upgrade and access to `gemini-3.5-flash-lite` and `gemini-3.1-flash-lite` is in scope. The owner verified this status for the existing project. A successful model-list request alone cannot verify billing. The app does not manage billing or query account payment information. Check [Google AI Studio](https://aistudio.google.com/), [pricing](https://ai.google.dev/gemini-api/docs/pricing), [limits](https://ai.google.dev/gemini-api/docs/rate-limits) and [terms](https://ai.google.dev/gemini-api/docs/terms) before any change.

1. On this laptop the key already exists in the ignored Streamlit secrets file. No key transfer or edit is needed. For a different machine, supply `GEMINI_API_KEY` via the process environment or a private `.streamlit/secrets.toml` entry. Never paste it into the app, a commit or an issue.
2. After verifying the free project, enable the option for the current PowerShell session using `$env:GUARDIAN_CROP_FREE_TIER="true"` **before starting** the app. Alternatively use `GUARDIAN_CROP_FREE_TIER = true` in the private secrets file. Environment settings take priority. The [template](.env.example) documents names only. No dotenv file is executed.
3. An adult may opt in for the displayed public crop photos. Confirm redistribution rights. Exclude people, location clues and sensitive details. Free inputs may be reviewed and used to improve Google's products. Each analysis click authorizes up to three readings of the displayed photos for that assessment, including a possible baseline crop check and a separate morphology check. No opt-in means local processing.
4. For local-only use set the flag to false and restart. If missing quota, denied access, an invalid response or a timeout occurs, read the actual mode before interpreting the result. Retry intentionally only after resolving the cause. No paid failover.

The REST client uses the [generateContent endpoint](https://ai.google.dev/api/generate-content) with [image inputs](https://ai.google.dev/gemini-api/docs/image-understanding) and [structured output](https://ai.google.dev/gemini-api/docs/structured-output). No prompts, images or headers are written to an application log. Keep HTTP debug tracing off. The chat and report renderer have no provider calls.
