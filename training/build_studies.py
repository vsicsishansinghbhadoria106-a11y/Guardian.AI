"""Generate standalone notebooks for additional grouped studies using shared cells."""
import json
from .build_field_notebooks import (ENV, EXTRA, IMPORTS, NOTES, PILOT, PLOT, PREPARE, SETUP,
                                    output, ROOT, FILES)

STUDIES = {
    "Reptile_India": ("Indian snakes and lizards", ["wildlife.py","india_snapshot.json","india_reptiles.py"]),
    "Oral_Conditions": ("Oral image categories", ["clinical_bench.py","oral_views.py","condition_studies.py"]),
    "Skin_Expanded": ("Skin photographs from additional patients",
                      ["requirements-pad.txt","clinical_bench.py","oral_views.py","condition_studies.py"]),
    "Crop_Transfer": ("Matched field comparison", [*EXTRA["Crop_Field"], "field_transfer.py"]),
}
GUIDES = {
    "Reptile_India": """[Research-grade iNaturalist records via GBIF](https://www.gbif.org/dataset/50c9509d-22c7-4a22-a47d-8c48425ef4a7). 128 medium photos from India (18.1 MB), one per recorder group, CC BY 4.0 or CC0. Credits stay with the private run. Six targets, one background taxon and two unseen species. Review both directions of the wolf snake and krait confusion, unknown acceptance and supported coverage together. Never approach, handle or assess animal safety using a prediction. Allow 15–60 minutes on free CPU, including package installation and 128 rate-limited licence checks.""",
    "Skin_Expanded": """[PAD-UFES-20](https://data.mendeley.com/datasets/zr7vgbcyr2/1) by Pacheco et al., [pinned redistribution](https://huggingface.co/datasets/Layered-Labs/PAD-UFES-20/tree/825a9881d898db8ba10ac03eec4823652f07acc5), CC BY 4.0. Eight shards, 3.61 GB. Allow 15 GB temporary space and 45–180 minutes on a free T4 if available. Exclude all 269 earlier participants. Select one image per new patient. Folds 3 and 4 train, 1 validates, 2 calibrates, 0 tests. ACK, BCC, NEV, SEK and a pooled rejection target containing SCC and MEL. Rejection cannot indicate health. The within-source patient test cannot validate generalisation to Indian phones or underrepresented skin types.""",
    "Oral_Conditions": """[SMART-OM v1](https://doi.org/10.6084/m9.figshare.31341790.v1), Behera et al., CC BY 4.0. About 538 MB of public ranges. Allow 20–90 minutes on free CPU. One original view per strict participant code. Exclude cross-camp codes, annotated siblings and the entire oral cancer folder. Variation and OPMD are publisher image categories. Normal-folder photos act as the rejection target. Camp W is held out. The older view task may include the same participants. No cancer detection, diagnosis, risk estimates or claim of clinical validity.""",
    "Crop_Transfer": """This optional reproduction compares training source and augmentation at an equal example budget with a frozen MobileNetV3Small. It never opens the independent reserve. Selection and calibration use separate SLIF groups from the earlier development pool. Plant identities and farms remain unverified. The study already ran locally. Skip it if you have the aggregate results. Allow 30–120 minutes on free CPU.\n\n""" + NOTES["Crop_Field"].split("\n\n",1)[1],
}
SAVE = """USE_DRIVE = False  #@param {type:"boolean"}
if USE_DRIVE:
    from google.colab import drive
    drive.mount('/content/drive')
    SAVE = Path('/content/drive/MyDrive/Guardian.AI/STUDY')
"""
CONDITION = """script('''from pathlib import Path
from training.condition_studies import run
from training.fit import dump
if not Path("aggregate.json").exists():
    dump(Path("aggregate.json"), run("SUBJECT"))''')
report = load("aggregate.json")
print("Participants by role", report["counts"], "Excluded", report["exclusions"])
comparison, evaluation = report["comparison"], report["evaluation"]"""

INDIA = """script('''import os
from pathlib import Path
from training.india_reptiles import run
study = run(Path("data/reptiles-india"), Path(os.environ["GUARDIAN_OUT"]))
Path("path.txt").write_text(str(study))''')
study = Path(read("path.txt"))
comparison = load(study/"comparison.json")
evaluation = load(study/"fp32/evaluation.json")
print("Lookalike and held-out species stress test", load(study/"stress.json"))
print("Private attribution", study/"attribution.json")"""

TRANSFER = """script('''import os
from pathlib import Path
from training.field_transfer import run
result = run(Path(Path("cohort.txt").read_text()), Path(os.environ["GUARDIAN_OUT"]))
Path("path.txt").write_text(str(result))''')
report = load(read("path.txt"))
print("Development counts", report["counts"])
print("Validation choice before calibration", report["selection"])
for recipe, data in report["reports"].items():
    print(recipe, "temperature", data["calibration"]["temperature"])
    for name in ("validation", "controlled", "development", "external", "unrelated"):
        result = data[name]
        print(name, {k:result[k] for k in ("accepted_accuracy", "coverage", "false_acceptance", "false_rejection", "macro_f1", "calibrated")})
    print("Changed argmax after masking the border", data["external"]["border_changes"])
    display(pd.DataFrame.from_dict(data["external"]["per_class"], orient="index"))
    matrix(data["external"]["confusion"], ["early","late","healthy","other"], recipe + " · field")"""


def build_study(key):
    title, extras = STUDIES[key]
    cells = []
    def add(text, kind="code"):
        cell = dict(cell_type=kind, id=f"study-{len(cells)}", metadata={},
                    source=text.strip().splitlines(keepends=True))
        if kind == "code":
            cell.update(execution_count=None, outputs=[])
        cells.append(cell)

    health = key in ("Skin_Expanded", "Oral_Conditions")
    note = ("Use only where this public benchmark may be processed. Do not upload scans. No Drive. "
            "Keep outputs private. Only aggregate results remain on normal completion. "
            "Dispose of the temporary runtime after use. A lost runtime requires restarting the study."
            if health else "Drive is optional. Keep the folder private and reuse identical settings to resume. "
            "Verified inputs are recreated locally. Checkpoints and results use separate experiment folders.")
    add(f"""# Guardian.AI · {title}
**ज्ञानेन रक्षणम् — Protection Through Knowledge**

Use a free Python 3 runtime. Review the embedded sources, then choose Runtime → Run all. No API key or paid fallback. Stop on changed provenance or checksum. The app remains disabled for classification.

{GUIDES[key]}

{note}""", "markdown")
    paths = f"BASE = Path('/content/guardian_{key.lower()}')\nSAVE = BASE/'runs'\n"
    add(IMPORTS + paths + ("" if health else SAVE.replace("STUDY",key)) + SETUP)
    add("## Pinned research code", "markdown")
    for name in [*FILES, *("training/"+f for f in extras)]:
        add("%%writefile " + name + "\n" + (ROOT/name).read_text(encoding="utf8"))
    add("## Preflight and GPU check", "markdown")
    add(ENV.replace("requirements.txt", "requirements-pad.txt") if key == "Skin_Expanded" else ENV)
    add("## Group, fit and evaluate", "markdown")
    if key == "Crop_Transfer":
        add(PREPARE)
        add(PLOT + TRANSFER)
    else:
        add(INDIA if not health else CONDITION.replace("SUBJECT", "skin" if key=="Skin_Expanded" else "oral"))
        add("## Aggregate results\nThe last output represents abstentions or unsupported inputs. "
            "No output is a deployment decision.", "markdown")
        add(PLOT + PILOT)
    return dict(nbformat=4, nbformat_minor=5, metadata={
        "kernelspec": {"display_name":"Python 3","language":"python","name":"python3"},
        "colab":{"name":output(key).name,"provenance":[]}}, cells=cells)


def write_studies():
    for key in STUDIES:
        output(key).write_text(json.dumps(build_study(key), ensure_ascii=False, indent=1)+"\n", encoding="utf8")
