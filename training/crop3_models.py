"""Pinned public research models. No remote Python code, pickle or app registration."""
from hashlib import sha256
from pathlib import Path

import requests

ROOT = Path(".local/crop3")
DINO = "rodynaemad/plant-disease-dinov2-small", "06ebf5e308e100fd000d738c42b059ebb5f58a16"
MAIZE = "Gopina/maize-disease-classifier", "812be29a9806d94f2d9a2cb84bc09b69b7974e62"
FILES = {
    "fasal": ("ai-journey-india/fasal-doctor-efficientnet-b0", "ccb74e85c733a5a1c1c199c4a4a9afc0f8006060",
              "model.onnx", 8157371, "b891d59b1777eff8ac290aaa6bd1db16f3beb1c027e527c76a1c60f922c75d33"),
    "dino": (*DINO,"onnx/model_with_features.onnx",88529932,
             "3bb0a1ce3ccc13d34ac17fc04e631765252419ac8377f966970765f473f6cb00"),
    "dino8": (*DINO, "onnx/model_with_features_quantized.onnx",24231170,
             "907fe4ed9d5f3fa6f6f6a9321a4564766e5136a2f316a2b23c930c3bfa13d72b"),
    "labels": (*DINO,"config.json",3943,"d25b5b7e0d596e35cde57d24f82f0c041b0c4568cc90ec281d92cba56f78a1fd"),
    "maize": (*MAIZE,"model.onnx",3784748,"f193ad03d26b0075edf796e753e92a20a93d9732ee1253f00a9cc9cd2f5279dc"),
    "maize8": (*MAIZE,"model_int8.onnx",1307773,"f4278502ee092f1cc28a5837ef75fefb0b4dcf3257d62d1de11f6c8d4de9e077"),
}


def asset(key, fetch=False):
    repo, rev, name, size, digest = FILES[key]
    # Preserve the original quantized cache. FP32 has a separate identity.
    filename = {"dino":"dino-float", "dino8":"dino"}.get(key,key)
    path = ROOT/(filename+Path(name).suffix)
    if key=="fasal" and (ROOT.parent/"crop-phase2/fasal.onnx").exists():
        path=ROOT.parent/"crop-phase2/fasal.onnx"
    if fetch and not path.exists():
        path.parent.mkdir(parents=True,exist_ok=True)
        url=f"https://huggingface.co/{repo}/resolve/{rev}/{name}"
        with requests.get(url,stream=True,timeout=(10,100)) as r:
            r.raise_for_status()
            data=r.raw.read(size+1,decode_content=True)
        if len(data)!=size or sha256(data).hexdigest()!=digest:
            raise ValueError("Publisher identity mismatch")
        with path.open("xb") as out:
            out.write(data)
    if path.is_symlink() or path.stat().st_size!=size:
        raise ValueError("Unexpected asset")
    data=path.read_bytes()
    if sha256(data).hexdigest()!=digest:
        raise ValueError("Unverified model")
    return data


if __name__=="__main__":
    import onnx
    for key in FILES:
        data=asset(key,True)
        print(key,len(data))
        if key=="labels":
            continue
        model=onnx.load_model_from_string(data)
        onnx.checker.check_model(model)
        print({x.name:[d.dim_value for d in x.type.tensor_type.shape.dim] for x in
               [*model.graph.input,*model.graph.output]},model.graph.node[-1].op_type)
