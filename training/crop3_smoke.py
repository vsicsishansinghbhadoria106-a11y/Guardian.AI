"""CPU smoke with generated inputs. Never use its package for evaluation or app import."""
from tempfile import TemporaryDirectory
from pathlib import Path
import numpy as np
from PIL import Image

from .crop3_train import LABELS,fit,export
from .crop3_bundle import install


def smoke():
    with TemporaryDirectory() as temp:
        root=Path(temp)
        (root/"data").mkdir()
        rng=np.random.default_rng(1703)
        rows=[]
        for split in ("train","validation","calibration","test"):
            for label in LABELS:
                name=str(len(rows))+".jpg"
                Image.fromarray(rng.integers(0,256,size=(160,160,3),dtype=np.uint8)).save(root/"data"/name)
                rows.append(dict(path=name,split=split,label=label))
        stats=dict(split_sha256="0"*64,synthetic=True)
        model,history,out=fit(root,rows,stats,root,epochs=(1,1))
        assert len(history)==2
        model,resumed,_=fit(root,rows,stats,root,epochs=(1,1))
        assert resumed==history
        package=export(model,root,rows,stats,history,out)
        print("Temporary import",install(package,root/"temporary"))
        print("SYNTHETIC SMOKE PASSED")


if __name__=="__main__":
    smoke()
