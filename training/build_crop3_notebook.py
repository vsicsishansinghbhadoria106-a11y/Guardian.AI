"""Build the self-contained Phase 3 notebook and optional private training kit."""
import argparse
from base64 import b64encode
from hashlib import sha256
import json
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

FILE=Path("notebooks/Guardian_AI_Crop_Phase3_Training.ipynb")
KIT=Path("Guardian-AI-Crop-Phase3-Training-Kit.zip")
SOURCES=["guardian_ml/runtime.py","guardian_ml/metrics.py","training/data.py","training/plantvillage.py",
         "training/crop3_aux.py","training/crop3_train.py","training/crop3_bundle.py","training/crop3_field.py",
         "training/crop3_models.py","training/crop3_sources.py","training/requirements.txt",
         "tools/import_crop_model.py"]
PIN="da0ec7aac2bb0307d3c951d0738e8be331949dc7d4b8d5e00d2939cd5857a600"


def source():
    files={key:Path(key).read_bytes().replace(b"\r\n",b"\n") for key in SOURCES}
    for module in ["guardian_ml","training"]:
        files[module+"/__init__.py"]=b""
    files["colab.txt"]=files["training/requirements.txt"].replace(b"tensorflow==",b"tensorflow[and-cuda]==")
    files["colab.txt"]+=b"\nrequests>=2.32,<3\nmatplotlib>=3.9,<4\n"
    return files


def archive(files):
    target=BytesIO()
    with ZipFile(target,"w") as z:
        for name,data in files.items():
            info=ZipInfo(name)
            z.writestr(info,data,compress_type=ZIP_DEFLATED)
    return target.getvalue()


def build():
    blob=archive(source())
    cells=[]
    def add(content,kind="code"):
        extra={} if kind=="markdown" else {"execution_count":None,"outputs":[]}
        cells.append(dict(cell_type=kind,source=content.strip().splitlines(keepends=True),metadata={},
                          id=f"crop3-{len(cells):02}",**extra))
    def md(s):
        add(s,"markdown")
    md("""# Guardian.AI · Potato disease research
Select a free GPU and choose **Run all**. Allow Drive access for recovery. This self-contained notebook
downloads public data only. It produces an experimental CPU model. It never enables predictions.

PlantVillage by Mohanty et al. ([source](https://huggingface.co/datasets/mohanty/PlantVillage), CC BY-SA 3.0)
provides controlled auxiliary images. PLDD-UP by Singh et al. ([source](https://doi.org/10.17632/3j4nfkvp2n.1),
CC BY 4.0) provides a small field diagnostic. Both sources have limitations. No fresh independent validation
or treatment recommendation is implied. ImageNet initialization has separate geographic and rights limitations.""")
    md("## 1 · Check runtime and install isolated dependencies")
    add("""import sys, subprocess, os, zipfile, hashlib, base64, io, shutil
from pathlib import Path
print(sys.version)
if sys.version_info[:2] not in ((3,11),(3,12),(3,13)):
    raise RuntimeError('Select a Colab runtime with Python 3.11 to 3.13')
if not shutil.which('nvidia-smi'):
    raise RuntimeError('Choose a free GPU in Runtime > Change runtime type, then Run all')
subprocess.run(['nvidia-smi','--query-gpu=name,memory.free,driver_version','--format=csv'],check=True)
work=Path('/content/guardian3')
work.mkdir(exist_ok=True)
if shutil.disk_usage(work).free < 16*10**9:
    raise RuntimeError('Use a fresh runtime with at least 16 GB free for the CUDA environment')
blob=base64.b64decode('BLOB_PLACEHOLDER',validate=True)
if hashlib.sha256(blob).hexdigest()!='BLOB_HASH':
    raise RuntimeError('Notebook source verification failed')
with zipfile.ZipFile(io.BytesIO(blob)) as z:
    for name in z.namelist():
        dest=work/name
        if not dest.resolve().is_relative_to(work.resolve()):
            raise ValueError('Unsafe member')
        dest.parent.mkdir(exist_ok=True,parents=True)
        dest.write_bytes(z.read(name))
python=work/'env/bin/python'
if not python.exists():
    subprocess.run([sys.executable,'-m','venv',str(work/'env')],check=True)
env=dict(os.environ,PYTHONHASHSEED='1703',MPLBACKEND='Agg',PYTHONPATH=str(work),TF_CPP_MIN_LOG_LEVEL='2')
def run(*args):
    with subprocess.Popen([str(python),'-u',*args],cwd=work,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True) as p:
        for line in p.stdout:
            print(line,end='',flush=True)
        if p.wait():
            raise RuntimeError('Child process failed. See the error above. Run all again after correction.')
run('-m','pip','install','--disable-pip-version-check','--no-cache-dir','-r','colab.txt')
run('-m','pip','check')
run('-c',"import tensorflow as tf, onnxruntime as ort, keras, tf2onnx; print(tf.__version__,keras.__version__,ort.__version__); assert tf.config.list_physical_devices('GPU'), 'TensorFlow cannot see the GPU. Select a compatible free runtime.'")
""".replace("BLOB_PLACEHOLDER",b64encode(blob).decode()).replace("BLOB_HASH",sha256(blob).hexdigest()))
    md("## 2 · Mount Drive for private epoch recovery and final outputs")
    add("""from google.colab import drive
drive.mount('/content/drive')
storage=Path('/content/drive/MyDrive/Guardian.AI/crop-phase3')
storage.mkdir(parents=True,exist_ok=True)
print('Checkpoint location',storage)
if shutil.disk_usage(storage).free < 500_000_000:
    raise RuntimeError('Free at least 500 MB in Drive for checkpoints')
env['STORAGE']=str(storage)
""")
    md("""## 3–5 · Download, verify and partition
Only five controlled folders are needed. The downloader verifies pinned byte ranges and
leaf groups. Apple scab and tomato early blight serve as out-of-scope inputs. Review the
sample grid and counts below. No test pixels enter model selection.""")
    add("""from IPython.display import display, Image as Preview
run('-c', '''from pathlib import Path
from training.crop3_train import setup, LABELS
from training.data import audit
from PIL import Image
import matplotlib.pyplot as plt
import json
root=Path("run")
rows,stats=setup(root)
audit(rows,LABELS)
if stats["split_sha256"]!="SPLIT_PIN":
    raise ValueError("Unexpected partition, aborting")
(root/"split.json").write_text(json.dumps([rows,stats]))
fig,axes=plt.subplots(2,4,figsize=(12,6))
for j,label in enumerate(LABELS):
    for i,row in enumerate([r for r in rows if r["split"]=="train" and r["label"]==label][:2]):
        with Image.open(root/"data"/row["path"]) as im:
            axes[i,j].imshow(im)
        axes[i,j].set_title(row["original"],fontsize=8)
        axes[i,j].axis("off")
fig.savefig("examples.png")
''')
display(Preview(filename=str(work/'examples.png')))
""".replace("SPLIT_PIN",PIN))
    md("""## 6–8 · Train the head and fine-tune the encoder
MobileNetV3Small receives RGB pixels in [0, 255] at 160 × 160 with internal scaling.
Training uses small rotations, horizontal flips, mild zoom, square-root class weights and dropout.
Recover complete epochs from the matching Drive run. The lowest validation loss across both stages wins.""")
    add("""run('-c','''import os,json
from pathlib import Path
from training.crop3_train import fit, export, setup
root=Path("run")
rows,stats=setup(root)
if json.loads((root/"split.json").read_bytes())[1]["split_sha256"]!=stats["split_sha256"]:
    raise ValueError("Partition changed")
model,history,out=fit(root,rows,stats,Path(os.environ["STORAGE"]))
archive=export(model,root,rows,stats,history,out)
Path("verified.txt").write_text(str(archive))
''')
""")
    md("""## 9–11 · Calibration, evaluation, export and CPU verification
The preceding job calibrates once, evaluates the publisher split and PLDD-UP after selection,
exports FP32 ONNX and checks parity. Inspect errors, coverage, unknown acceptance and class metrics.
A missing error grid means there were no raw mistakes on the publisher split.""")
    add("""import json
package=Path((work/'verified.txt').read_text())
for image in ['training_curves.png','confusion_matrix.png','errors.png']:
    chart=work/'run/package'/image
    if chart.exists():
        display(Preview(filename=str(chart)))
run('-c',"from training.crop3_bundle import validate, unpack; from pathlib import Path; print('Validated',validate(unpack(Path('verified.txt').read_text())))")
with zipfile.ZipFile(package) as z:
    for name in ['crop_calibration.json','evaluation_results.json','crop_model_metadata.json']:
        print(z.read(name).decode())
""")
    md("## 12 · Download the verified experiment. Keep the ZIP intact for local import.")
    add("""from google.colab import files
print('Drive archive',package)
print('SHA-256',hashlib.sha256(package.read_bytes()).hexdigest())
files.download(str(package))
""")
    for cell in cells:
        if cell["cell_type"]=="code":
            compile("".join(cell["source"]),cell["id"],"exec")
    return json.dumps(dict(cells=cells,nbformat=4,nbformat_minor=5,
          metadata=dict(accelerator="GPU",kernelspec=dict(display_name="Python 3",name="python3",
                                                          language="python"))),ensure_ascii=False,indent=1)+"\n"


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("--kit",action="store_true")
    args=cli.parse_args()
    FILE.write_text(build(),encoding="utf8",newline="\n")
    print(FILE)
    if args.kit:
        files=source()
        for path in (FILE,Path("CROP_TRAINING_GUIDE.md"),Path("CROP_MODEL_CARD.md")):
            files[str(path.as_posix())]=path.read_bytes()
        data=archive(files)
        if not KIT.exists():
            KIT.open("xb").write(data)
        if KIT.read_bytes()!=data:
            raise ValueError("Preserve previously generated kit")
        print(KIT,sha256(data).hexdigest())
