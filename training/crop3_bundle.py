"""Portable, experimental potato model package. No release registry writes."""
from hashlib import sha256
import json
import os
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_STORED, ZIP_DEFLATED

import numpy as np

from guardian_ml.runtime import image_contract, validate_labels, probabilities

LABELS = ("early_blight","late_blight","healthy","__unknown__")
SCHEMA = "guardian-potato-aux-1"
PAYLOAD = {"crop_model.onnx","crop_labels.json","crop_calibration.json","crop_preprocessing.json",
           "training_history.json","evaluation_results.json","confusion_matrix.png","training_curves.png",
           "model_card.md","parity.json"}
META="crop_model_metadata.json"
LIMIT = 32*1024*1024
STORE = Path(".local/crop3/imports")


def require(ok,message):
    if not ok:
        raise ValueError(message)


def digest(data):
    return sha256(data).hexdigest()


def encode(obj):
    return json.dumps(obj,sort_keys=True,allow_nan=False,indent=2).encode()


def fixtures():
    y,x=np.indices((160,160))
    return np.stack([np.stack(((x+c)%256,(y*c)%256,(x+2*y+c)%256),axis=2)
                     for c in (1,71,139)]).astype(np.float32)


def load_graph(data):
    import onnx
    import onnxruntime as ort
    require(0<len(data)<=LIMIT,"Model size")
    model=onnx.load_model_from_string(data)
    graph=model.graph
    require(not model.functions and not model.training_info and not graph.sparse_initializer,"Unsupported graph")
    require(len(graph.node)<1500 and all(op.domain in ("","ai.onnx") and 11<=op.version<=19
                                        for op in model.opset_import),"Unexpected opset")
    allowed=set("Add Mul Sub Div Conv Relu Sigmoid Clip Identity Transpose Reshape Squeeze Unsqueeze "
                "ReduceMean GlobalAveragePool MatMul Gemm BatchNormalization HardSigmoid HardSwish "
                "Pad MaxPool AveragePool Flatten Concat Cast Shape Gather Slice Constant".split())
    for node in graph.node:
        require(node.domain in ("","ai.onnx") and node.op_type in allowed,"Unsupported operation "+node.op_type)
        for attr in node.attribute:
            require(attr.type not in (attr.GRAPH,attr.GRAPHS,attr.TENSORS,attr.SPARSE_TENSOR,attr.SPARSE_TENSORS)
                    and not attr.t.external_data and not attr.t.data_location,"Nested graph or external data")
    for t in graph.initializer:
        require(not t.external_data and not t.data_location and max(t.dims,default=1)<=1000000,
                "External or oversized tensor")
    require({p.key:p.value for p in model.metadata_props}.get("guardian.labels")==digest(encode(LABELS)),
            "Label mapping does not match graph")
    onnx.checker.check_model(model)
    opt=ort.SessionOptions()
    opt.intra_op_num_threads=2
    opt.inter_op_num_threads=1
    opt.add_session_config_entry("session.intra_op.allow_spinning","0")
    session=ort.InferenceSession(data,sess_options=opt,providers=["CPUExecutionProvider"])
    inputs,outputs=session.get_inputs(),session.get_outputs()
    require(len(inputs)==len(outputs)==1 and inputs[0].shape==[1,160,160,3]
            and outputs[0].shape==[1,4] and inputs[0].type==outputs[0].type=="tensor(float)",
            "Unexpected model dimensions or dtype")
    return session


def infer(session,batch):
    result=np.concatenate([session.run(None,{session.get_inputs()[0].name:x[None]})[0] for x in batch])
    require(result.shape==(len(batch),4) and np.isfinite(result).all(),"Invalid logits")
    return result


def unique(pairs):
    obj=dict(pairs)
    require(len(pairs)==len(obj),"Duplicate key")
    return obj


def validate(files):
    require(set(files)==PAYLOAD|{META},"Package members")
    def read(name):
        return json.loads(files[name],object_pairs_hook=unique)
    meta=read(META)
    require(meta["schema"]==SCHEMA and meta["status"]=="experimental" and meta["crop"]=="potato"
            and meta["architecture"]=="MobileNetV3Small" and meta["output"]=="logits"
            and re.fullmatch("[0-9a-f]{64}",meta["split_sha256"]),"Metadata")
    require(meta["hashes"]=={k:digest(files[k]) for k in PAYLOAD},"Payload integrity")
    require(validate_labels(read("crop_labels.json"))==LABELS,"Class order")
    require(read("crop_preprocessing.json")==image_contract(160),"Preprocessing")
    cal=read("crop_calibration.json")
    require(.05<=cal["temperature"]<=20 and 0<=cal["margin"]<=1 and 0<=cal["threshold"]<=1,
            "Calibration")
    result=read("evaluation_results.json")
    require(result["labels"]==list(LABELS) and read("training_history.json"),"Evaluation metadata")
    session=load_graph(files["crop_model.onnx"])
    actual=infer(session,fixtures())
    expected=np.asarray(read("parity.json"),np.float32)
    require(expected.shape==actual.shape and np.isfinite(expected).all()
            and np.max(np.abs(actual-expected))<=.001
            and np.array_equal(actual.argmax(1),expected.argmax(1)),"Export parity")
    probabilities(actual,cal["temperature"])
    return digest(files[META])


def unpack(archive):
    require(Path(archive).stat().st_size<=LIMIT,"Oversize package")
    with ZipFile(archive) as z:
        members=z.infolist()
        require(len(members)==len(PAYLOAD)+1 and {x.filename for x in members}==PAYLOAD|{META},
                "Duplicate, unsafe or unexpected member")
        require(sum(i.file_size for i in members)<=LIMIT and all(
            i.compress_type in (ZIP_STORED,ZIP_DEFLATED) and not i.flag_bits&1 and
            (i.external_attr>>16)&0o170000 in (0,0o100000) and i.filename==i.orig_filename for i in members),
            "Archive entry or size")
        return {i.filename:z.read(i) for i in members}


def install(archive=None,store=STORE):
    store.mkdir(exist_ok=True,parents=True)
    pointer=store/"selection.json"
    state=json.loads(pointer.read_bytes()) if pointer.exists() else {}
    if archive:
        files=unpack(archive)
        ident=validate(files)
        target=store/ident
        if not target.exists():
            with TemporaryDirectory(dir=store) as temp:
                incoming=Path(temp)/"staged"
                incoming.mkdir()
                for name,data in files.items():
                    (incoming/name).write_bytes(data)
                incoming.rename(target)
    else:
        ident=state.get("previous","")
        require(re.fullmatch("[0-9a-f]{64}",ident),"No verified rollback")
        target=store/ident
    require(not target.is_symlink() and target.resolve().parent==store.resolve(),"Unsafe destination")
    saved={k:(target/k).read_bytes() for k in PAYLOAD|{META}}
    require(validate(saved)==ident,"Stored version changed")
    if state.get("active")!=ident:
        with TemporaryDirectory(dir=store) as temp:
            new=Path(temp)/"selection.json"
            new.write_bytes(encode(dict(active=ident,previous=state.get("active",""))))
            os.replace(new,pointer)
    return ident


class Imported:
    """Load the explicitly selected owner export for offline research only."""
    hosts=frozenset({"potato"})
    names=["potato/"+label.replace("_"," ") for label in LABELS]

    def __init__(self,store=STORE):
        ident=json.loads((store/"selection.json").read_bytes())["active"]
        require(re.fullmatch("[0-9a-f]{64}",ident),"Selection")
        target=store/ident
        require(target.resolve().parent==store.resolve(),"Selection outside store")
        files={k:(target/k).read_bytes() for k in PAYLOAD|{META}}
        require(validate(files)==ident,"Selection mismatch")
        self.session=load_graph(files["crop_model.onnx"])
        self.cal=json.loads(files["crop_calibration.json"])

    def __call__(self,im):
        from guardian_ml.runtime import preprocess
        logits=infer(self.session,preprocess(im,160))
        return probabilities(logits,self.cal["temperature"])[0].tolist(),[]

    def eligible(self,p):
        from guardian_ml.runtime import decide
        return bool(decide(np.asarray(p),LABELS,self.cal["threshold"],self.cal["margin"]).label)
