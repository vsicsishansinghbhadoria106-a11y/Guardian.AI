# Guardian.AI · Crop Phase 3 training

## What this run can establish

The benchmarked models missed most field conditions. This experiment tests whether a small
potato-specific head can recognize early and late blight while rejecting two non-potato categories.
It is a controlled auxiliary transfer experiment. It cannot establish Indian field reliability,
solve miner recognition or authorize any release. Repeating the existing tomato run would not
answer this question. No previous Indian evaluation photo enters training.

## Run on a free GPU

1. Open [the notebook on Colab](https://colab.research.google.com/github/vsicsishansinghbhadoria106-a11y/Guardian.AI/blob/codex/crop-functional-v1/notebooks/Guardian_AI_Crop_Phase3_Training.ipynb).
2. Select **Runtime → Change runtime type → T4 GPU** if available for free. If no free GPU is available, wait. Use Python 3.12 if offered.
3. Choose **Run all** and approve your own Drive mount for checkpoint recovery. No keys, dataset login, folder edits or manual label mapping are required. No Gemini calls occur in training.
4. Keep the runtime connected. After interruption, open the same notebook and run all again. The data are rechecked, and training resumes at the last fully saved epoch in the matching recipe. Keep the checkpoints private. A changed recipe should start in a different directory.
5. Wait for the final validation message and automatic **Guardian-AI-Crop-Phase3-Model.zip** download. The cell prints its SHA-256 and exact Drive path under **MyDrive/Guardian.AI/crop-phase3**. Return that ZIP and printed hash for local evaluation. Do not publish it or install someone else's ZIP.

Allow roughly 120–170 MB of public image/metadata traffic with range support, several GB
for Python, TensorFlow and CUDA packages, at least 16 GB of free ephemeral storage and
500 MB of free Drive storage. Plan for roughly 20–75 minutes including setup on a free T4.
These are planning ranges, not a measured Colab runtime. The download stops if a server
ignores byte ranges or integrity checks fail. Reconnect to a fresh free runtime if local
cache data are incomplete. Notebook source is embedded and verified. The data sources
are pinned separately. No results from a full GPU run have been verified.

## Local import after owner review

Use the project research environment with NumPy, Pillow, ONNX and ONNX Runtime from
`training/requirements.txt`. From the repository root, after comparing the external SHA-256
to the notebook output, use this single command.

```powershell
python tools/import_crop_model.py --archive Guardian-AI-Crop-Phase3-Model.zip
```

This validates the members, checksums, preprocessing, graph contract, labels, calibration
and numeric fixtures before switching the experimental pointer inside `.local/crop3/imports`.
A failure leaves the old pointer intact. Re-importing the same version leaves history intact.
Rollback to the previous verified study with `python tools/import_crop_model.py --rollback`.
There is no previous version on the first import. Hashes check integrity, not authorship.

For local analysis use `python -m training.crop3_eval new --imported` with the local
recordings. The registry stays empty. Do not copy the ONNX into an application models folder.
Review the raw confusion matrix, class recall, calibration sweep, known coverage and
unknown acceptance before considering a fresh, independently reviewed validation study.

## Reproduction

The embedded source can be regenerated with `python -m training.build_crop3_notebook`.
The optional `--kit` flag adds this guide, the model card, the notebook and its explicit
source list to a private ZIP. The generated model, recordings and photo files stay out of Git.
The local synthetic exercise is `python -m training.crop3_smoke`. Its tiny random data exercise
software only. They say nothing about disease recognition.
