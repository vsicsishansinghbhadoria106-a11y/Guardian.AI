"""Auxiliary potato pretraining. This job has no authority to release predictions."""
from collections import Counter
import json
from pathlib import Path
import random
import shutil
import time
from zipfile import ZipFile, ZIP_DEFLATED

import numpy as np
from PIL import Image

from guardian_ml.metrics import calibrate,evaluate
from guardian_ml.runtime import image_contract,preprocess
from .crop3_aux import obtain, LABELS
from .crop3_bundle import (SCHEMA, META, digest, encode, fixtures, infer, load_graph,
                           validate, unpack, require)

SEED=1703
SIZE=160
NAME="Guardian-AI-Crop-Phase3-Model.zip"


def setup(root,cache=None):
    import tensorflow as tf
    random.seed(SEED)
    np.random.seed(SEED)
    tf.keras.utils.set_random_seed(SEED)
    root=Path(root)
    root.mkdir(exist_ok=True,parents=True)
    require(shutil.disk_usage(root).free>1400000000,"Allow 1.4 GB free space")
    rows,stats=obtain(root/"data",cache)
    return rows,stats


def dataset(root,rows,training=False,batch=32,epoch=0):
    import tensorflow as tf
    names=[str(Path(root)/"data"/row["path"]) for row in rows]
    y=[LABELS.index(row["label"]) for row in rows]
    def decode(path,label):
        photo=tf.io.decode_image(tf.io.read_file(path),channels=3,expand_animations=False)
        photo.set_shape((None,None,3))
        return tf.image.resize(tf.cast(photo,tf.float32),(SIZE,SIZE),antialias=True),label
    ds=tf.data.Dataset.from_tensor_slices((names,y))
    if training:
        ds=ds.shuffle(len(rows),seed=SEED+epoch,reshuffle_each_iteration=False)
    return ds.map(decode,num_parallel_calls=2).batch(batch).prefetch(1)


def network(weights="imagenet"):
    import tensorflow as tf
    k=tf.keras
    backbone=k.applications.MobileNetV3Small(input_shape=(SIZE,SIZE,3),weights=weights,
                 include_top=False,pooling="avg",include_preprocessing=True,name="encoder")
    backbone.trainable=False
    x=k.Input(shape=(SIZE,SIZE,3),name="rgb")
    y=k.layers.RandomFlip("horizontal",seed=SEED)(x)
    y=k.layers.RandomRotation(.035,fill_mode="reflect",seed=SEED+1)(y)
    y=k.layers.RandomZoom(.08,seed=SEED+2)(y)
    y=backbone(y,training=False)
    y=k.layers.Dropout(.2,seed=SEED+3)(y)
    return k.Model(x,k.layers.Dense(4,name="logits")(y))


def configure(model,stage):
    import tensorflow as tf
    k=tf.keras
    if stage=="tuned":
        enc=model.get_layer("encoder")
        enc.trainable=True
        for i,layer in enumerate(enc.layers):
            layer.trainable=i>=len(enc.layers)-22 and not isinstance(layer,k.layers.BatchNormalization)
    model.compile(optimizer=k.optimizers.Adam(.001 if stage=="head" else .00005),
                  loss=k.losses.SparseCategoricalCrossentropy(from_logits=True),metrics=["accuracy"],
                  jit_compile=False)
    return model


def atomic(path,blob):
    temp=path.with_name("next-"+path.name)
    temp.write_bytes(blob)
    temp.replace(path)


def fit(root,rows,stats,storage,epochs=(7,6),weights="imagenet"):
    """Persist full optimizer checkpoints, best validation states and epoch history."""
    import tensorflow as tf
    k=tf.keras
    train=[r for r in rows if r["split"]=="train"]
    valid=[r for r in rows if r["split"]=="validation"]
    counts=Counter(r["label"] for r in train)
    balance={i:(len(train)/(4*counts[name]))**.5 for i,name in enumerate(LABELS)}
    recipe=digest(encode([SCHEMA,stats["split_sha256"],epochs,weights,SEED,tf.__version__,k.__version__]))
    out=Path(storage)/recipe[:20]
    out.mkdir(exist_ok=True,parents=True)
    history=[]
    for stage,limit in zip(("head","tuned"),epochs,strict=True):
        p=out/stage
        p.mkdir(exist_ok=True)
        state=p/"state.json"
        log=json.loads(state.read_bytes()) if state.exists() else []
        def checkpoint(i):
            return p/f"epoch-{i}.keras"
        if log:
            model=k.models.load_model(checkpoint(len(log)))
            print("Recovered",stage,len(log))
        else:
            if stage=="head":
                model=network(weights)
                model.summary()
            else:
                model=k.models.load_model(best,compile=False)
            configure(model,stage)
        best_epoch=lambda:1+int(np.argmin([row["val_loss"] for row in log]))
        while len(log)<limit and (not log or len(log)-best_epoch()<3):
            if log and len(log)-best_epoch()==2:
                model.optimizer.learning_rate.assign(model.optimizer.learning_rate*.4)
            i=len(log)+1
            print(stage,"epoch",i,"of",limit)
            outcome=model.fit(dataset(root,train,True,epoch=i),validation_data=dataset(root,valid),
                              epochs=1,class_weight=balance,verbose=2)
            row={key:float(items[0]) for key,items in outcome.history.items()}
            require(all(np.isfinite(v) for v in row.values()),"Training produced invalid values")
            temp=p/"pending.keras"
            model.save(temp)
            temp.replace(checkpoint(i))
            log.append(dict(row,stage=stage,epoch=i))
            atomic(state,encode(log))
        best=checkpoint(best_epoch())
        history.extend(log)
    # Choose between the two stages using validation loss alone.
    winner=min(history,key=lambda x:x["val_loss"])
    path=out/winner["stage"]/("epoch-"+str(winner["epoch"])+".keras")
    return k.models.load_model(path,compile=False),history,out


def predict(model,root,rows):
    values=[]
    for i in range(0,len(rows),32):
        batch=[]
        for r in rows[i:i+32]:
            with Image.open(Path(root)/"data"/r["path"]) as im:
                batch.append(preprocess(im,SIZE)[0])
        values.append(model(np.stack(batch),training=False).numpy())
    return np.concatenate(values),np.array([LABELS.index(r["label"]) for r in rows])


def choose_policy(logits,truth,temp):
    """Select a research operating point using calibration only. Expose the whole sweep."""
    sweep=[]
    for threshold in (.5,.65,.75,.85,.95):
        for margin in (.05,.15,.3):
            m=evaluate(logits,truth,LABELS,temp,threshold,margin)
            sweep.append(dict(threshold=threshold,margin=margin,coverage=m["known_coverage"],
                              unknown_acceptance=m["unknown_false_acceptance"],
                              macro_f1=m["after_rejection"]["macro_f1"]))
    return max(sweep,key=lambda r:(r["macro_f1"],-r["unknown_acceptance"],r["coverage"])),sweep


def export(model,root,rows,stats,history,out):
    import tensorflow as tf
    import tf2onnx
    import onnx
    import matplotlib.pyplot as plt
    cal_rows=[r for r in rows if r["split"]=="calibration"]
    x,y=predict(model,root,cal_rows)
    cal=calibrate(x,y)
    chosen,sweep=choose_policy(x,y,cal["temperature"])
    cal.update(chosen,sweep=sweep)
    test=[r for r in rows if r["split"]=="test"]
    logits,y=predict(model,root,test)
    m=evaluate(logits,y,LABELS,cal["temperature"],cal["threshold"],cal["margin"])
    m["dataset"]=stats
    if not stats.get("synthetic"):
        from .crop3_field import field
        examples=field(root,rows)
        external,target=predict(model,root,examples)
        m["field_diagnostic"]=evaluate(external,target,LABELS,cal["temperature"],cal["threshold"],cal["margin"])
        m["field_hashes"]=[Path(r["path"]).stem for r in examples]
    m["benchmark"]="PlantVillage publisher test. No independent India validation."
    print(json.dumps(m,indent=2))
    work=Path(root)/"package"
    work.mkdir(exist_ok=True)
    fig,ax=plt.subplots(1,2,figsize=(10,4))
    for a,metric in zip(ax,["accuracy","loss"]):
        for prefix in ("","val_"):
            a.plot([r[prefix+metric] for r in history],label=prefix+metric)
        a.legend()
        a.set_xlabel("Epoch")
    fig.tight_layout()
    fig.savefig(work/"training_curves.png")
    plt.show()
    plt.close(fig)
    fig,ax=plt.subplots(figsize=(7,6))
    matrix=m["raw"]["confusion"]
    ax.imshow(matrix,cmap="Blues")
    for i,row in enumerate(matrix):
        for j,value in enumerate(row):
            ax.text(j,i,str(value),ha="center",color="darkorange")
    ax.set_xticks(range(4),LABELS,rotation=30)
    ax.set_yticks(range(4),LABELS)
    ax.set(xlabel="Predicted",ylabel="Publisher label")
    fig.tight_layout()
    fig.savefig(work/"confusion_matrix.png")
    plt.show()
    plt.close(fig)
    wrong=np.flatnonzero(logits.argmax(1)!=y)[:4]
    if len(wrong):
        fig,axs=plt.subplots(1,len(wrong),figsize=(12,3),squeeze=False)
        for ax,i in zip(axs[0],wrong):
            with Image.open(Path(root)/"data"/test[i]["path"]) as im:
                ax.imshow(im)
            ax.set_title(LABELS[y[i]]+" -> "+LABELS[logits[i].argmax()],fontsize=8)
            ax.axis("off")
        fig.savefig(work/'errors.png')
        plt.close(fig)
    spec=[tf.TensorSpec([1,SIZE,SIZE,3],tf.float32,name="rgb")]
    @tf.function(input_signature=spec)
    def forward(rgb):
        return model(rgb,training=False)
    graph,_=tf2onnx.convert.from_function(forward,input_signature=spec,opset=17)
    # tf2onnx declares ai.onnx.ml even when the graph contains only core operators.
    for spec in list(graph.opset_import):
        if spec.domain=="ai.onnx.ml" and all(n.domain!=spec.domain for n in graph.graph.node):
            graph.opset_import.remove(spec)
    onnx.helper.set_model_props(graph,{"guardian.labels":digest(encode(LABELS))})
    blob=graph.SerializeToString()
    session=load_graph(blob)
    expected=model(fixtures(),training=False).numpy()
    demo=[]
    for r in test[:12]:
        with Image.open(Path(root)/"data"/r["path"]) as im:
            demo.append(preprocess(im,SIZE)[0])
    start=time.perf_counter()
    actual=infer(session,np.stack(demo))
    m["seconds_per_cpu_image"]=(time.perf_counter()-start)/len(demo)
    error=float(np.abs(actual-logits[:len(demo)]).max())
    require(error<=.001 and np.array_equal(actual.argmax(1),logits[:len(demo)].argmax(1)),"CPU export drift")
    m["parity_max_error"]=error
    files={"crop_model.onnx":blob,"crop_labels.json":encode(LABELS),
           "crop_calibration.json":encode(cal),"crop_preprocessing.json":encode(image_contract(SIZE)),
           "evaluation_results.json":encode(m),"training_history.json":encode(history),
           "parity.json":encode(expected.tolist()),
           "model_card.md":("# Guardian.AI experimental potato study\n\n"
             "PlantVillage by Mohanty et al. CC BY-SA 3.0. ImageNet initialization for full runs. "
             "See https://huggingface.co/datasets/mohanty/PlantVillage . "
             "No Indian validation or crop gate. Never use for treatment.\n").encode()}
    for image in ("training_curves.png","confusion_matrix.png"):
        files[image]=(work/image).read_bytes()
    files[META]=encode(dict(schema=SCHEMA,status="experimental",crop="potato",architecture="MobileNetV3Small",
                            output="logits",split_sha256=stats["split_sha256"],
                            hashes={k:digest(v) for k,v in files.items()}))
    ident=validate(files)
    path=out/ident[:16]/NAME
    path.parent.mkdir(exist_ok=True,parents=True)
    if not path.exists():
        with ZipFile(path,"x",compression=ZIP_DEFLATED) as z:
            for name,data in files.items():
                z.writestr(name,data)
    require(validate(unpack(path))==ident,"Archive mismatch")
    print("Verified experimental artifact",path)
    return path
