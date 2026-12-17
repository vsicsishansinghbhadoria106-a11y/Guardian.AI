"""Regenerate the standalone crop notebook from the tested modules, without secret or data files."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "notebooks" / "Guardian_AI_Crop.ipynb"
FILES = [
    "guardian_ml/__init__.py", "guardian_ml/runtime.py", "guardian_ml/metrics.py",
    "guardian_ml/benchmark.py", "training/__init__.py", "training/plantvillage.py",
    "training/plantdoc.py", "training/data.py", "training/fit.py", "training/export.py",
    "training/requirements.txt",
]


def build():
    cells = []
    def add(text, kind="code"):
        cell = dict(cell_type=kind, id=f"guardian-{len(cells):02d}", metadata={},
                    source=text.strip().splitlines(keepends=True))
        if kind == "code":
            cell.update(outputs=[], execution_count=None)
        cells.append(cell)

    add("""# Guardian.AI · Tomato leaf research
**ज्ञानेन रक्षणम् — Protection Through Knowledge**

Use a standard free Google Colab CPU or GPU runtime. Do not buy units or enable a paid fallback. Run all cells and authorize the optional Drive mount for persistent recovery. Code is embedded, with no GitHub account or API key needed. This notebook is for public crop photos only. No patient or user scans.

**Research only.** [PlantVillage](https://huggingface.co/datasets/mohanty/PlantVillage) by Hughes, Salathé and Mohanty, [study](https://doi.org/10.3389/fpls.2016.01419), [CC BY-SA 3.0 as listed](https://creativecommons.org/licenses/by-sa/3.0/). Changes include selecting and regrouping labels, deduplicating, resizing and training flips. The optional [PlantDoc](https://github.com/pratikkayal/PlantDoc-Dataset) stress sample by Singh et al. uses the repository's [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) declaration. Source rights need separate review before distributing any artifacts. No release or commercial permission is inferred.

Keep the same settings and rerun all cells after interruption. Saved feature chunks, optimizer moments, best weights, schedule and epoch counters are reused when the experiment identity matches. The 160 px frozen feature extractor is a resource-conscious baseline. No training accuracy is assumed.""", "markdown")
    add("""from pathlib import Path
import os, sys, subprocess, json, shutil
assert (3, 11) <= sys.version_info[:2] <= (3, 13), 'Use a Colab Python 3.11–3.13 runtime'
USE_DRIVE = True  #@param {type:"boolean"}
COMPACT = False  #@param {type:"boolean"}
EXTERNAL = True  #@param {type:"boolean"}
SIZE = 160  #@param [160,224] {type:"raw"}
if USE_DRIVE:
    from google.colab import drive
    drive.mount('/content/drive')
BASE = Path('/content/guardian_crop')
SAVE = Path('/content/drive/MyDrive/Guardian.AI/crop') if USE_DRIVE else BASE / 'runs'
for p in (BASE / 'guardian_ml', BASE / 'training', SAVE):
    p.mkdir(exist_ok=True, parents=True)
os.chdir(BASE)
print('Checkpoints:', SAVE, 'Persistent:', USE_DRIVE)""")
    add("""## Embedded code

These cells write the reviewed training code to the temporary runtime. Do not replace them with downloaded dataset scripts.""", "markdown")
    for name in FILES:
        add("%%writefile " + name + "\n" + (ROOT / name).read_text(encoding="utf8"))

    add("""## Isolated dependencies

The temporary Python environment keeps the notebook kernel unchanged. The first installation can take several minutes and several GB. GPU packages are requested only if the runtime already exposes an NVIDIA GPU. The CPU path works without one.""", "markdown")
    add("""PY = BASE / 'env/bin/python'
def run(*args):
    clean = {k: v for k, v in os.environ.items() if k not in ('PYTHONPATH', 'PYTHONHOME')}
    subprocess.run([str(a) for a in args], check=True, cwd=BASE, env=clean)
def script(source):
    run(PY, '-u', '-c', source)
if not PY.exists():
    run(sys.executable, '-m', 'venv', '--without-pip', str(BASE / 'env'))
gpu = shutil.which('nvidia-smi') is not None and subprocess.run(['nvidia-smi', '-L'],capture_output=True).returncode == 0
packages = ['tensorflow[and-cuda]==2.20.0'] if gpu else []
# Colab may lack ensurepip. Use the kernel's pip with the isolated interpreter as target.
pip = [sys.executable, '-m', 'pip', '--python', PY]
run(*pip, 'install', '--quiet', '-r', 'training/requirements.txt', *packages)
run(*pip, 'check')
os.environ.update(OPENBLAS_NUM_THREADS='1', TF_DETERMINISTIC_OPS='1', TF_CPP_MIN_LOG_LEVEL='2')
os.environ['GUARDIAN_RUNS'] = str(SAVE)
os.environ['GUARDIAN_SIZE'] = str(SIZE)
os.environ['GUARDIAN_COMPACT'] = str(int(COMPACT))
os.environ['GUARDIAN_EXTERNAL'] = str(int(EXTERNAL))
script("import tensorflow as tf, onnxruntime, tf2onnx; print(tf.__version__, tf.config.list_physical_devices('GPU'))")""")

    add("""## Data preparation and leakage audit

Fetch about 138 MB of pinned source ranges and metadata. Preserve source test groups. Retain only unambiguous class-specific leaf identifiers. Cluster exact pixels, perceptual neighbors and source groups before splitting. Other covers leaf mold, apple scab and healthy potato. These examples alone do not validate rejection of irrelevant photos.""", "markdown")
    add("""run(PY, '-u', '-m', 'training.data', 'data/plantvillage')
details = json.loads(Path('data/plantvillage/audit.json').read_text())
assert sum(sum(row.values()) for row in details['counts'].values()) == 4652
expected = '5f123dc34d3c8ca7d58ca062244ad2cfadbc9f6115abe10c27453cb012b5c6d0'
if details['split_sha256'] != expected:
    raise ValueError('The split differs from the pinned research partition. Review source and decoder versions.')
print('Full split:', details['split_sha256'])""")
    add("""## Compare models on validation only

All three models get identical examples, loss weighting, train-only augmentations and scheduling. Early stop after six epochs without improvement. Within 0.01 validation macro F1 of the best model choose the smallest one. Calibration and test photos are excluded from selection. COMPACT is for a fast smoke experiment, with one image per group and much smaller counts.""", "markdown")
    add("""setup = '''
import json, os
from pathlib import Path
from training.data import split_hash
from training.fit import crop_config, compact, experiment_dir, compare
p = Path('data/plantvillage')
info = json.loads((p/'audit.json').read_text())
all_rows = json.loads((p/'splits.json').read_text())
assert split_hash(all_rows) == info['split_sha256']
small = bool(int(os.environ['GUARDIAN_COMPACT']))
rows = compact(all_rows) if small else all_rows
cfg = crop_config(info, batch=8 if small else 16, size=int(os.environ['GUARDIAN_SIZE']))
folder = experiment_dir(Path(os.environ['GUARDIAN_RUNS']), cfg, rows)
Path('selected.txt').write_text(str(folder))
'''
script(setup + '''
print('Examples', len(rows), 'Experiment', folder)
print('Validation winner', compare(p, rows, cfg, folder))
''')
folder = Path(Path('selected.txt').read_text())
comparison = json.loads((folder / 'comparison.json').read_text())
for name, record in comparison['validation'].items():
    print(name, 'best epoch', record['epoch'], 'parameters', record['parameters'],
          'validation macro F1', round(record['macro_f1'], 4))""")
    add("""## Calibrate, export, evaluate

Temperature is fitted separately for each precision on a disjoint calibration set. The 0.75 confidence and 0.15 margin are provisional operating points. Compare exported logits with Keras, then run source test metrics and a separate PlantDoc probe. Quantization calibration uses training photos only. A generic tomato leaf folder is a provisional healthy proxy and the negatives are mosaic examples. If the external host is unavailable, retry later or set EXTERNAL to false and record the missing check. Do not use these test sets for tuning.""", "markdown")
    add("""script(setup + '''
from training.export import export
from training.plantdoc import probe
from training.fit import dump
winner = json.loads((folder/'comparison.json').read_text())['winner']
other = Path('data/plantdoc')
external = None
if int(os.environ['GUARDIAN_EXTERNAL']):
    held = probe(other, all_rows)
    dump(folder/'external_sources.json', held)
    external = other, held
export(p, rows, cfg, folder, winner, external)
''')""")
    add("""## Results and confusion matrices

Rows are reference labels. The last column after rejection includes every abstention. Read accepted error together with coverage and false acceptance. Undefined ratios appear as missing values. Neither precision is enabled in the app.""", "markdown")
    add("""import matplotlib.pyplot as plt
import pandas as pd
for kind in ('fp32', 'int8'):
    report = json.loads((folder / kind / 'evaluation.json').read_text())
    print(kind, 'bytes', report['model_bytes'], 'calibration', report['calibration'],
          'max absolute parity difference', report['parity_max_abs'])
    for partition in ('locked_test', 'external'):
        if partition not in report:
            print(partition, 'not evaluated')
            continue
        scores = report[partition]
        print(partition, {k:v for k,v in scores.items() if not isinstance(v,(list,dict))})
        fig, axes = plt.subplots(1, 2, figsize=(12, 4))
        for ax, key in zip(axes, ('raw', 'after_rejection')):
            metrics = scores[key]
            print(key, 'accuracy', metrics['accuracy'], 'macro F1', metrics['macro_f1'])
            display(pd.DataFrame(metrics['per_class']).T)
            matrix = metrics['confusion']
            ax.imshow(matrix, cmap='Blues')
            for i, row in enumerate(matrix):
                for j, value in enumerate(row):
                    ax.text(j, i, str(value), ha='center', va='center',
                            color='white' if value > max(map(max, matrix)) / 2 else 'black')
            ax.set_xticks(range(len(matrix)), scores['labels'], rotation=40, ha='right')
            ax.set_yticks(range(len(matrix)), scores['labels'])
            ax.set_title(kind + ' · ' + partition + ' · ' + key)
        fig.tight_layout()
        plt.show()""")
    add("""## CPU benchmark and output

These CPU measurements describe the Colab host only. Repeat on the intended Windows device. Keep all files private. No tests here constitute approval. The output directories contain labels, manifest, evaluation and model files. The FP32 folder includes the Keras reference. No patient or user photos are required.""", "markdown")
    add("""example = next(Path('data/plantvillage/raw/color/Tomato___Early_blight').glob('*'))
for kind in ('fp32','int8'):
    for threads in (1, 2):
        raw = subprocess.check_output([str(PY), '-m', 'guardian_ml.benchmark', str(folder/kind),
                                       str(example), '--threads', str(threads)], text=True,
                                      env={k:v for k,v in os.environ.items() if k not in ('PYTHONPATH','PYTHONHOME')})
        (folder/kind/f'colab_cpu_{threads}.json').write_text(raw)
        print(kind, raw)
print('Private research artifacts:', folder)
if not USE_DRIVE:
    print('Ephemeral runtime. Save checkpoints before disconnecting.')""")
    return dict(nbformat=4, nbformat_minor=5, metadata={
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "colab": {"name": OUTPUT.name, "provenance": []}}, cells=cells)


if __name__ == "__main__":
    OUTPUT.write_text(json.dumps(build(), ensure_ascii=False, indent=1) + "\n", encoding="utf8")
