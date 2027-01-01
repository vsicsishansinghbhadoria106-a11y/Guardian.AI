"""Generate four self-contained India research notebooks. No automatic permissions."""
import ast
import json
from pathlib import Path

from .build_notebook import FILES, ROOT
from .notebook_runtime import RUNNER
from .india_jobs import BLOCKERS

TITLE = {"crop":"Tomato leaf conditions", "reptile":"Reptile species",
         "skin":"Skin conditions", "oral":"Oral conditions"}
CODE = [*FILES, *("training/"+name+".py" for name in (
    "sources", "openimages", "field_sources", "cohorts", "field_metrics", "farm_audit",
    "india_policy", "india_crop", "india_partition", "india_evaluation", "india_jobs", "india_runner"))]
OUTPUT = ROOT/"notebooks"/"india"


def path(domain):
    return OUTPUT/("Guardian_AI_IN_"+domain.title()+".ipynb")


START = """import json, os, shutil, subprocess, sys
from pathlib import Path
DOMAIN = 'DOMAIN_KEY'
OPEN_LOCK = False
BASE = Path('/content/guardian_india')/DOMAIN
for directory in (BASE/'training', BASE/'guardian_ml'):
    directory.mkdir(exist_ok=True, parents=True)
os.chdir(BASE)
print('Guardian.AI · India research ·', DOMAIN)
print('The independent test stays closed.')"""


PREFLIGHT = """from runpy import run_path
job_module = run_path(str(BASE/'training/india_jobs.py'))
status = job_module['readiness'](DOMAIN, cloud=True)
ready = status['ready']
if not ready:
    print('Training paused before installation or image download.')
    print(status['reason'])
    print('No GPU time is needed for this check. No edits or uploads are required.')
else:
    print('Approved archive size in bytes', status['bytes'])"""


ENV = RUNNER + """if ready:
    if not (3, 11) <= sys.version_info[:2] <= (3, 13):
        raise RuntimeError('Select a Python 3.11 to 3.13 runtime')
    if not PY.exists():
        run(sys.executable, '-m', 'venv', '--without-pip', BASE/'env')
    gpu = bool(shutil.which('nvidia-smi') and subprocess.run(
        ['nvidia-smi','-L'], capture_output=True).returncode == 0)
    pip = [sys.executable, '-m', 'pip', '--python', PY]
    packages = ['tensorflow[and-cuda]==2.20.0'] if gpu else []
    run(*pip, 'install', '--quiet', '-r', 'training/requirements.txt', *packages)
    run(*pip, 'check')
    os.environ.update(OPENBLAS_NUM_THREADS='1', TF_DETERMINISTIC_OPS='1',
                      TF_CPP_MIN_LOG_LEVEL='2', TF_FORCE_GPU_ALLOW_GROWTH='true')
    script('import tensorflow as tf, onnxruntime, tf2onnx; print(tf.__version__, tf.config.list_physical_devices("GPU"))')
    print('Runtime includes GPU' if gpu else 'CPU runtime, no paid fallback')"""


TRAIN = """completed = False
if ready:
    work = BASE/'research'
    run(PY, '-u', '-m', 'training.india_runner', DOMAIN, '--colab', '--root', work)
    result = json.loads((work/'latest.json').read_text(encoding='utf8'))
    if not result['ready'] or result['domain'] != DOMAIN:
        raise RuntimeError('Mismatched result')
    completed = True"""


PLOTS = """if completed:
    from zipfile import ZipFile
    import matplotlib.pyplot as plt
    folder = Path(result['run'])
    for item in result['reports']:
        model = item['validation']
        v = item['offline_validation'] if DOMAIN == 'crop' else model
        print(item['arm'], item['architecture'], 'best epoch', item['best_epoch'])
        if DOMAIN == 'crop':
            print('Calibration sample', item['calibration']['camera_checks'])
            print('Before camera checks', model['final']['supported_coverage'])
            print('Errors among high-confidence answers', v['high_confidence']['accepted_error'])
            print('Temperature using one view per plant (diagnostic)', item['plant_sensitivity']['temperature'])
            fig, ax = plt.subplots(figsize=(5, 4))
            ax.plot([0,1], [0,1], '--', color='gray')
            for stage, bins in v['reliability'].items():
                points = [b for b in bins if b['count']]
                ax.plot([b['mean_confidence'] for b in points], [b['accuracy'] for b in points],
                        marker='o', label=stage)
            ax.set(xlim=(0,1), ylim=(0,1), xlabel='Mean confidence', ylabel='Observed accuracy',
                   title='Scored validation photos' if v['scored'] else 'No scored validation photos')
            ax.legend()
            plt.show()
            plt.close(fig)
            print('Camera retakes', item['retake_reasons'], 'Scored', v['scored'], 'of', v['n'])
        print('Validation metrics', {k:v['final'][k] for k in (
            'supported_macro_f1','accepted_accuracy','supported_coverage','false_acceptance','false_rejection')})
        print('Per class', v['final']['per_class'])
        print('Calibration', v['before'], v['after'], 'Parity error', item['parity_max_abs'])
        fig, axes = plt.subplots(1, 3, figsize=(19, 5), constrained_layout=True)
        epochs, lr, score, acc = zip(*item['history'])
        axes[0].plot(epochs, score, label='Macro F1')
        axes[0].plot(epochs, acc, label='Accuracy')
        axes[0].set(xlabel='Epoch', title='Validation history', ylim=(0,1))
        axes[0].legend()
        for ax, stage in zip(axes[1:], ('raw','final')):
            matrix = (model if stage == 'raw' else v)[stage]['confusion']
            names = v['labels']
            ax.imshow(matrix, cmap='Blues')
            ax.set(xticks=range(len(names)), yticks=range(len(names)), yticklabels=names,
                   xlabel='Predicted or withheld', ylabel='Reference', title=stage)
            ax.set_xticklabels(names, rotation=70, ha='right')
            for i,row in enumerate(matrix):
                for j,n in enumerate(row):
                    ax.text(j, i, str(n), ha='center', va='center', color='darkorange')
        plt.show()
        plt.close(fig)
    archive = folder.with_suffix('.zip')
    if not archive.exists():
        with ZipFile(archive, 'x', allowZip64=True) as z:
            for item in result['reports']:
                name = item['arm']+'-'+item['architecture']+'.zip'
                z.write(folder/name, name)
    print('Private research package. Do not publish or register this candidate.')
    from google.colab import files
    files.download(str(archive))"""


def graph_check():
    """Embed the existing self-contained check without historical evaluation entry points."""
    text = (ROOT/"training/field_eval.py").read_text(encoding="utf8")
    check, = (n for n in ast.parse(text).body if isinstance(n, ast.FunctionDef)
              and n.name == "finalize_graph")
    return ast.get_source_segment(text, check)


def build(domain):
    cells = []

    def add(text, kind="code"):
        cell = dict(cell_type=kind, id=f"in-{domain}-{len(cells):02d}",
                    source=text.strip().splitlines(keepends=True), metadata={})
        if kind == "code":
            cell.update(execution_count=None, outputs=[])
        cells.append(cell)

    note = ("Clinical transfer is disabled. No personal images, Drive mount or patient data. "
            "Only approved local studies can run the clinical engine."
            if domain in ("oral", "skin") else
            "During an approved study, rerun all cells in the same runtime to recover checkpoints. "
            "A discarded runtime loses local files. No Drive mount or billing is required.")
    add(f"""# Guardian.AI · India · {TITLE[domain]}

**Current status.** {BLOCKERS[domain]}

Choose **Runtime → Run all** for the automated eligibility check. This revision requires no GPU. An unavailable dataset stops the workflow before package installation and acquisition. Never edit approvals, upload personal files or use a previously exposed test set.

{note}

When authorized, the research pipeline uses the isolated Python environment, a verified development archive, deterministic grouped partitions, frozen transfer learning, checkpoint recovery, calibration and validation-only FP32 parity. No application release, diagnosis or safety claim.""", "markdown")
    add(START.replace("DOMAIN_KEY", domain))
    add("## Embedded project source\nOnly the India job entry point is executed.", "markdown")
    for name in CODE:
        add("%%writefile "+name+"\n"+(ROOT/name).read_text(encoding="utf8"))
    add("%%writefile training/field_eval.py\n"+graph_check())
    for title, code in (("Source permission and privacy checks", PREFLIGHT),
                        ("Isolated environment and device detection", ENV),
                        ("Prepare data, train and verify FP32", TRAIN),
                        ("Validation charts and private package", PLOTS)):
        add("## "+title, "markdown")
        add(code)
    return dict(nbformat=4, nbformat_minor=5, metadata={
        "kernelspec":{"name":"python3","display_name":"Python 3","language":"python"},
        "colab":{"name":path(domain).name,"provenance":[]}}, cells=cells)


def write():
    OUTPUT.mkdir(exist_ok=True, parents=True)
    for domain in TITLE:
        path(domain).write_text(json.dumps(build(domain), ensure_ascii=False, indent=1)+"\n", encoding="utf8")


if __name__ == "__main__":
    write()
