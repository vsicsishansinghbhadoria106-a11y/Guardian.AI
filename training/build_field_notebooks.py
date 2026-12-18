"""Build reproducible research notebooks without embedding images, secrets or outputs."""
import json
from .build_notebook import ROOT, FILES

TITLES = {
    "Crop_Field": "Tomato leaves in the field",
    "Oral_Views": "Oral camera views",
    "Skin": "Skin image benchmark",
    "Reptile": "Indian lizard species and unseen taxa",
}
EXTRA = {
    "Crop_Field": ["sources.py", "openimages.py", "field_sources.py", "cohorts.py",
                   "field_fit.py", "field_metrics.py", "field_eval.py", "progressive.py", "field_protocol.py", "field_benchmark.py"],
    "Skin": ["requirements-pad.txt", "clinical_bench.py"],
    "Oral_Views": ["clinical_bench.py", "oral_views.py"],
    "Reptile": ["wildlife.py", "gbif_snapshot.json", "gbif_study.py"],
}
NOTES = {
    "Crop_Field": """Run all cells on a free GPU if available. Allow 0.7 GB of data transfers for development, several GB for packages and at least 15 GB working space. Plan 45–180 minutes for initial setup, downloads and training. This is an estimate. A CPU runtime defaults to one frozen encoder. Leave OPEN_LOCK off. You can authorize Drive to save checkpoints, including learned features and weights. Keep this folder private. To recover, use the same runtime type and settings and run all cells again. Source images are recreated in temporary storage.

[PlantVillage](https://huggingface.co/datasets/mohanty/PlantVillage) by Hughes, Salathé and Mohanty (card CC BY-SA 3.0), [SLIF-Tomato](https://www.kaggle.com/datasets/romiyalgeorge/slif-tomato-dataset) by George, Thuseethan, Ragel, Pakeerathan, Sivalingam and Mithuran ([paper](https://doi.org/10.1007/s00521-026-12271-0), CC BY 4.0), [Open Images](https://storage.googleapis.com/openimages/web/download_v7.html) (per-photo CC BY 2.0, annotation CC BY 4.0). Author and source URLs stay in data/generalisation/openimages/credits.json. Development comparisons use [PlantDoc](https://github.com/pratikkayal/PlantDoc-Dataset) by Singh et al. and [Waykule v3](https://www.kaggle.com/datasets/vidyawaykule/real-image-tomato-leaf-disease-dataset), listed CC BY 4.0. [OLID I](https://zenodo.org/records/8105154) CC BY 4.0 is reserved. Review upstream rights before any reuse. Modifications include subsetting, resizing, grouping, augmentation and remapping.""",
    "Oral_Views": """Use only the pinned public [SMART-OM v1](https://doi.org/10.6084/m9.figshare.31341790.v1) normal views from Behera et al. (CC BY 4.0). This exercise distinguishes two camera views and other views. It cannot detect disease or rule it out. One image per parsed participant, held-out camp. About 0.46 GB of data. Run only where processing this public research set is permitted. No Drive mount. Temporary images, checkpoints and model are removed on normal exit. Dispose of the runtime after use. Only aggregate outputs are retained during the session.""",
    "Skin": """Use only the fixed 288-row public [PAD-UFES-20](https://data.mendeley.com/datasets/zr7vgbcyr2/1) [shard](https://huggingface.co/datasets/Layered-Labs/PAD-UFES-20) from Pacheco et al. (CC BY 4.0). First image per patient in this shard, two study labels and an other class that includes serious conditions. About 0.49 GB of data. This exercise has no diagnostic use. Run only where processing this public research set is permitted. No Drive mount. Temporary images, checkpoints and model are removed on normal exit. Dispose of the runtime after use. Only aggregate outputs are retained during the session.""",
    "Reptile": """[iNaturalist Research-grade Observations via GBIF](https://www.gbif.org/dataset/50c9509d-22c7-4a22-a47d-8c48425ef4a7). Recheck the media license and checksum of each of 96 medium derivatives before training. About 14 MB of photos. Keep the generated private attribution.json with any permitted use. Only CC BY 4.0 and CC0 media qualify. No precise locations, account credentials or original photos are embedded. Two lizard targets, one background species and one unseen gecko. Previously probed photos constitute development data. Never infer safety, handling advice or venom from these scores. Keep files private and dispose of the temporary runtime after use.""",
}
IMPORTS = """from pathlib import Path
import os, sys, subprocess, json, shutil
assert (3, 11) <= sys.version_info[:2] <= (3, 13), 'Use Python 3.11–3.13'
def read(path):
    return Path(path).read_text(encoding='utf8')
def load(path):
    return json.loads(read(path))
"""
SETTINGS = """USE_DRIVE = True  #@param {type:"boolean"}
ALL_BACKBONES = True  #@param {type:"boolean"}
FINE_TUNE = True  #@param {type:"boolean"}
OPEN_LOCK = False  #@param {type:"boolean"}
if USE_DRIVE:
    from google.colab import drive
    drive.mount('/content/drive')
    SAVE = Path('/content/drive/MyDrive/Guardian.AI/field-study')
if OPEN_LOCK and not USE_DRIVE:
    raise ValueError('A permanent receipt is mandatory')
"""
SETUP = """for p in (BASE/'guardian_ml', BASE/'training', SAVE):
    p.mkdir(exist_ok=True, parents=True)
os.chdir(BASE)
print('Run location', SAVE)"""
ENV = r"""import re
PY = BASE/'env/bin/python'
def run(*args):
    env = {k:v for k,v in os.environ.items() if k not in ('PYTHONPATH', 'PYTHONHOME')}
    # Colab may discard a child process's inherited stdout and stderr.
    with subprocess.Popen([str(a) for a in args], cwd=BASE, env=env, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, text=True, encoding='utf8', errors='replace') as proc:
        try:
            for line in proc.stdout:
                print(re.sub(r'https?://\S+', '[URL hidden]', line), end='', flush=True)
            status = proc.wait()
        except BaseException:
            proc.kill()
            raise
    if status:
        raise RuntimeError(f'Process exited with status {status}. Check the output above before retrying.')
def script(source):
    run(PY, '-u', '-c', source)
if not PY.exists():
    run(sys.executable, '-m', 'venv', '--without-pip', BASE/'env')
nvidia = bool(shutil.which('nvidia-smi') and subprocess.run(
    ['nvidia-smi','-L'], capture_output=True).returncode == 0)
packages = ['tensorflow[and-cuda]==2.20.0'] if nvidia else []
pip = [sys.executable, '-m', 'pip', '--python', PY]
run(*pip, 'install', '--quiet', '-r', 'training/requirements.txt', *packages)
run(*pip, 'check')
os.environ.update(OPENBLAS_NUM_THREADS='1', TF_DETERMINISTIC_OPS='1',
                  TF_CPP_MIN_LOG_LEVEL='2', TF_FORCE_GPU_ALLOW_GROWTH='true',
                  GUARDIAN_OUT=str(SAVE))
script('''import tensorflow as tf
from pathlib import Path
import json
devices = tf.config.list_physical_devices('GPU')
print('TensorFlow', tf.__version__, 'GPU count', len(devices))
Path('device.json').write_text(json.dumps(bool(devices)))''')
GPU = load('device.json')
if nvidia and not GPU:
    print('NVIDIA detected but TensorFlow cannot use it. CPU fallback is active.')"""

PLOT = """import matplotlib.pyplot as plt
import pandas as pd
def matrix(values, labels, title):
    fig, ax = plt.subplots(figsize=(5, 3.6))
    ax.imshow(values, cmap='Blues')
    for y,row in enumerate(values):
        for x,n in enumerate(row):
            ax.text(x, y, str(n), ha='center', va='center',
                    color='white' if n > max(map(max,values))*.55 else 'black')
    ax.set_xticks(range(len(labels)), labels, rotation=30, ha='right')
    ax.set_yticks(range(len(labels)), labels)
    ax.set(xlabel='Prediction', ylabel='Reference', title=title)
    fig.tight_layout()
    plt.show()
    plt.close(fig)
def show_history(items, title):
    fig, ax = plt.subplots(figsize=(7, 3))
    for name, history in items.items():
        ax.plot([r[0] for r in history], [r[2] for r in history], marker='.', label=name)
    ax.set(title=title, ylabel='Validation macro F1', xlabel='Epoch', ylim=(0,1.02))
    ax.legend(fontsize=8)
    fig.tight_layout()
    plt.show()
    plt.close(fig)
"""

PREPARE = """script('''from training.field_protocol import prepare
from pathlib import Path
folder = prepare()
Path("cohort.txt").write_text(str(folder))''')
print("Membership verified", read("cohort.txt"))"""

TRAIN = """models = ['MobileNetV3Small', 'EfficientNetB0', 'EfficientNetV2B0']
if not (GPU and ALL_BACKBONES):
    models = models[:1]
os.environ['GUARDIAN_TUNE'] = str(int(GPU and FINE_TUNE))
print('Encoders', models, 'Progressive tuning', bool(GPU and FINE_TUNE))
for name in models:
    print('Starting', name, flush=True)
    os.environ['GUARDIAN_ENCODER'] = name
    script('''import os
from pathlib import Path
import tensorflow as tf
tf.config.experimental.enable_tensor_float_32_execution(False)
from training.field_protocol import train
name = os.environ["GUARDIAN_ENCODER"]
folder = Path(Path("cohort.txt").read_text())
out = train(folder, Path(os.environ["GUARDIAN_OUT"]), name, bool(int(os.environ["GUARDIAN_TUNE"])))
Path(name+".txt").write_text(str(out))''')
run_dirs = [read(name+'.txt') for name in models]
Path('runs.json').write_text(json.dumps(run_dirs))
script('''from pathlib import Path
from training.field_protocol import choose
from training.fit import dump
import json
choice = choose(Path(Path("cohort.txt").read_text()),
                [Path(p) for p in json.loads(Path("runs.json").read_text())])
dump(Path("selection.json"), choice)''')
print('Validation selection', load('selection.json'))"""

CURVES = """curves, summary, stages = {}, [], {}
import hashlib
tune_version = hashlib.sha256(Path('training/progressive.py').read_bytes()).hexdigest()[:12]
for name, path in zip(models, run_dirs):
    val = load(Path(path)/'validation.json')
    head = val['heads']['mixed']
    curves[name] = head['history']
    progress = Path(path)/('progressive-'+tune_version)/'history.json'
    best = None
    if progress.exists():
        rows = load(progress)
        best = max(e['score'] for e in rows)
        stages[name] = [[e['epoch'],e['lr'],e['score']] for e in rows]
    summary.append(dict(encoder=name, frozen=head['macro_f1'], tuned=best,
                        parameters=val['encoder_parameters'], feature_seconds=val['extraction_seconds']))
display(pd.DataFrame(summary))
show_history(curves, 'Frozen encoders with mixed-source training')
if stages:
    show_history(stages, 'Progressive fine-tuning')"""

EXPORT = """script('''from pathlib import Path
import tensorflow as tf
tf.config.experimental.enable_tensor_float_32_execution(False)
from training.field_protocol import export_selection, education
from training.fit import dump
from training.cohorts import read
artifacts = export_selection(Path(Path("cohort.txt").read_text()), read(Path("selection.json")))
dump(Path("outputs.json"), artifacts)
best = Path(artifacts.get("fine", artifacts["mixed"]))
print("Educational follow-ups", education(read(best/"evaluation.json")["external"]["hierarchical"]))''')
artifacts = load('outputs.json')
for kind, path in artifacts.items():
    print(kind, path, 'FP32 bytes', (Path(path)/'model.onnx').stat().st_size)
    print('Labels', load(Path(path)/'labels.json'))
    print('Parity', load(Path(path)/'manifest.json')['parity'])"""

SCORES = """def rates(row):
    def fmt(key):
        m = row[key]
        if not m['total']:
            return '—'
        low, high = m['ci95']
        return f"{m['count']}/{m['total']} ({low:.1%}–{high:.1%})"
    return {key:fmt(key) for key in ('coverage','false_acceptance','false_rejection','accepted_accuracy')}
table = []
for kind, path in artifacts.items():
    for split, result in load(Path(path)/'evaluation.json').items():
        for policy in ('flat','hierarchical'):
            if policy not in result:
                continue
            r = result[policy]
            table.append(dict(recipe=kind, partition=split, decision=policy, **rates(r),
                              F1=r['macro_f1'], **(r['calibrated'] or {}), median_ms=result['median_ms']))
display(pd.DataFrame(table))
best = Path(artifacts.get('fine', artifacts['mixed']))
for partition, result in load(best/'evaluation.json').items():
    print(partition, 'Input quality', result['quality_counts'])
    for policy in ('flat','hierarchical'):
        r = result[policy]
        if partition == 'unrelated':
            print(policy, 'False accepts by category')
            display(pd.DataFrame.from_dict(r['acceptance_by_category'], orient='index'))
        else:
            matrix(r['confusion'], r['labels'][:-1]+['other / reject'], partition+' · '+policy)
            display(pd.DataFrame.from_dict(r['per_class'], orient='index'))
print('Private research candidate', best, 'No app registration')"""

LOCK = """if OPEN_LOCK:
    if not USE_DRIVE:
        raise ValueError('Persistent storage is required')
    script('''import os
from pathlib import Path
from training.field_protocol import final_test
from training.cohorts import read
paths = read(Path("outputs.json"))
result = final_test(Path(Path("cohort.txt").read_text()), Path(paths.get("fine", paths["mixed"])),
                    Path(os.environ["GUARDIAN_OUT"]))
print("Independent results recorded", result["size"])''')
    locked = load(SAVE/'independent-result.json')['evaluation']
    for policy in ('flat','hierarchical'):
        print(policy, rates(locked[policy]))
else:
    print('Independent evaluation is locked. No predictions were run on OLID I.')"""

HEALTH = """script('''from pathlib import Path
from training.clinical_bench import research_run
from SOURCE_MODULE import SOURCE_NAME
if not list(Path(".local/DOMAIN").glob("*.json")):
    research_run(SOURCE_NAME)''')
[report_path] = list(Path('.local/DOMAIN').glob('*.json'))
report = load(report_path)
comparison, evaluation = report['comparison'], report['evaluation']
print('Participant counts', report['counts'])"""

REPTILE = """script('''from pathlib import Path
import os
from training.gbif_study import run
folder = run(Path("data/wildlife"), Path(os.environ["GUARDIAN_OUT"]))
Path("result.txt").write_text(str(folder))''')
study = Path(read('result.txt'))
comparison, evaluation = load(study/'comparison.json'), load(study/'fp32/evaluation.json')
print('Attribution stays in data/wildlife/attribution.json')"""

PILOT = """show_history({name:r['history'] for name,r in comparison['validation'].items()}, 'Validation only')
print('FP32 maximum logit difference', evaluation['parity_max_abs'])
print('Calibration', evaluation['calibration'])
test = evaluation['locked_test']
for mode in ('raw', 'after_rejection'):
    print(mode, 'macro F1', test[mode]['macro_f1'])
    matrix(test[mode]['confusion'], test['labels'], mode)
    display(pd.DataFrame.from_dict(test[mode]['per_class'], orient='index'))
print('Known coverage', test['known_coverage'], 'Other accepted', test['unknown_false_acceptance'])
print('Research benchmark only. No classifier is enabled.')"""

def output(key):
    return ROOT / "notebooks" / ("Guardian_AI_" + key + ".ipynb")


def files(key):
    return [*FILES, *("training/"+f for f in EXTRA[key])]


def build(key):
    cells = []

    def add(source, kind="code"):
        cell = dict(cell_type=kind, id="guardian-%02d" % len(cells), metadata={},
                    source=source.strip().splitlines(keepends=True))
        if kind == "code":
            cell.update(execution_count=None, outputs=[])
        cells.append(cell)

    def prose(source):
        add(source, "markdown")

    crop = key == "Crop_Field"
    prose(f"""# Guardian.AI · {TITLES[key]}
**ज्ञानेन रक्षणम् — Protection Through Knowledge**

Private research with public benchmark data only. Never upload user photos or private records. Use a standard free Colab runtime with no paid fallback and no API keys. Select Runtime → Run all. Stop on any provenance or checksum error. The application, release registry and original notebooks stay unchanged.

{NOTES[key]}""")
    add(IMPORTS + f"BASE = Path('/content/guardian_{key.lower()}')\nSAVE = BASE/'runs'\n"
        + (SETTINGS if crop else "") + SETUP)
    prose("## Embedded source\nThese cells write local code to the temporary runtime. No remote scripts are executed.")
    for name in files(key):
        add("%%writefile " + name + "\n" + (ROOT / name).read_text(encoding="utf8"))
    prose("## Isolated runtime\nInstall pinned training dependencies, check compatibility and detect available GPUs.")
    add(ENV.replace("requirements.txt", "requirements-pad.txt") if key == "Skin" else ENV)
    if crop:
        prose("""## Acquire and check public inputs
Validate source hashes, license fields, leaf and photographer groups, pixel hashes and perceptual neighbors. Drop conflicting groups. Only explicit publisher labels enter the healthy class. Development benchmarks stay separate from validation, calibration and the independent reserve.""")
        add(PREPARE)
        prose("""## Fit and select on validation only
Use identical 160 px views, augmentation seeds, class weighting and stopping rules. Compare frozen heads and, when selected, two stages of fine-tuning with frozen normalization statistics. Within 0.01 macro F1 of the best result, prefer the smaller encoder and then its frozen version. Validation contains controlled photos and negatives. It cannot establish field performance.""")
        add(TRAIN)
        add(PLOT + CURVES)
        prose("""## Export the selected encoder
Compare a controlled-data head and a mixed-source head, plus the staged weights when selected. Fit separate temperatures using calibration only. Check FP32 ONNX logits on CPU against Keras, verify labels and record content hashes before accepting an export.""")
        add(EXPORT)
        prose("""## Development results
The last confusion column includes abstentions. Macro F1 covers supported classes present in that partition. Accepted accuracy includes errors on unsupported inputs. Intervals are approximate 95% Wilson intervals. Calibration includes all quality-passing inputs. A dash means no denominator. The CPU timings include input verification and preprocessing.""")
        add(SCORES)
        prose("## CPU check\nMeasure the chosen FP32 graph in fresh CPU processes. The Colab CPU differs from the target laptop. Timings include hashes, decoding, preprocessing and the two-head decision.")
        add("""for threads in (1,2):
    run(PY, '-m', 'training.field_benchmark', read('cohort.txt'), best, '--threads', threads)""")
        prose("""## Independent evaluation stays closed
Leave OPEN_LOCK false during model development. The Bangladesh reserve covers only publisher-labelled healthy tomato and unsupported inputs. It cannot validate either blight. After freezing selection and thresholds in writing, an authorized single run may set OPEN_LOCK true in the same persistent folder. Keep that receipt. Never rerun by changing folders or clearing markers. Reserve a new cohort for future decisions.""")
        add(LOCK)
    else:
        prose("## Grouped benchmark\nKeep related images together. Fit a MobileNetV3Small head and calibrate on separate groups. Verify the FP32 export locally.")
        if key == "Reptile":
            add(REPTILE)
        else:
            skin = key == "Skin"
            add(HEALTH.replace("SOURCE_MODULE", "training.clinical_bench" if skin else "training.oral_views")
                .replace("SOURCE_NAME", "pad" if skin else "oral").replace("DOMAIN", "skin" if skin else "oral"))
        prose("## Aggregate development results\nThe last column after rejection includes all abstentions. This is a repeatable pilot, with no independent clinical or taxonomic clearance.")
        add(PLOT + PILOT)
    return dict(nbformat=4, nbformat_minor=5, metadata={
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "colab": {"name": output(key).name, "provenance": []}}, cells=cells)


if __name__ == "__main__":
    for domain in TITLES:
        output(domain).write_text(json.dumps(build(domain), ensure_ascii=False, indent=1)+"\n", encoding="utf8")
