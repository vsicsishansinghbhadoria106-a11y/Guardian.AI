"""Frozen CLIP image/text comparisons. No user image, label or file identifier cached."""
from functools import lru_cache
from hashlib import sha256
from threading import Lock

import numpy as np
from PIL import Image, ImageOps

from .assets import REV, ROOT, verified

MODEL = "CLIP ViT-B/32 int8 "+REV[:8]
CROPS = {
    "tomato": ("Solanum lycopersicum", "टमाटर", "vegetable"),
    "potato": ("Solanum tuberosum", "आलू", "tuber"),
    "wheat": ("Triticum spp.", "गेहूँ", "cereal"),
    "rice": ("Oryza spp.", "धान", "cereal"),
    "maize": ("Zea mays", "मक्का", "cereal"),
    "sugarcane": ("Saccharum spp.", "गन्ना", "sugar crop"),
    "mustard": ("Brassica spp.", "सरसों", "oilseed"),
    "cotton": ("Gossypium spp.", "कपास", "fibre"),
    "brinjal": ("Solanum melongena", "बैंगन", "vegetable"),
    "chilli": ("Capsicum spp.", "मिर्च", "vegetable"),
    "okra": ("Abelmoschus esculentus", "भिंडी", "vegetable"),
    "onion": ("Allium cepa", "प्याज", "bulb"),
    "garlic": ("Allium sativum", "लहसुन", "bulb"),
    "pea": ("Pisum sativum", "मटर", "pulse"),
    "chickpea": ("Cicer arietinum", "चना", "pulse"),
    "soybean": ("Glycine max", "सोयाबीन", "oilseed"),
    "mango": ("Mangifera indica", "आम", "fruit"),
    "banana": ("Musa spp.", "केला", "fruit"),
    "guava": ("Psidium guajava", "अमरूद", "fruit"),
    "papaya": ("Carica papaya", "पपीता", "fruit"),
    "lemon": ("Citrus limon", "नींबू", "fruit"),
    "grape": ("Vitis spp.", "अंगूर", "fruit"),
    "apple": ("Malus domestica", "सेब", "fruit"),
    "tea": ("Camellia sinensis", "चाय", "plantation"),
    "castor bean": ("Ricinus communis", "अरंडी", "oilseed"),
    "Indian flat bean": ("Lablab purpureus", "सेम", "pulse"),
    "long bean": ("Vigna unguiculata", "बरबटी", "vegetable"),
    "bell pepper": ("Capsicum annuum", "शिमला मिर्च", "vegetable"),
    "cucumber": ("Cucumis sativus", "खीरा", "vegetable"),
    "peanut": ("Arachis hypogaea", "मूंगफली", "oilseed"),
    "sunflower": ("Helianthus annuus", "सूरजमुखी", "oilseed"),
    "strawberry": ("Fragaria spp.", "स्ट्रॉबेरी", "fruit"),
    "orange": ("Citrus spp.", "संतरा", "fruit"),
}
ALIASES = {"brinjal":"eggplant", "maize":"corn", "chilli":"chili pepper",
           "rice":"paddy rice", "Indian flat bean":"hyacinth bean", "long bean":"yardlong bean"}
PLANT = ("plant leaf", "diseased plant leaves", "farm crop growing in soil",
         "fruit growing on a tree", "a close up of damage to a leaf", "plant stem")
OTHER = ("a person", "a face", "an animal", "a building", "a car", "furniture", "a meal",
         "a landscape", "a computer screen", "text on a screenshot", "a drawing",
         "a household object", "a pet", "a room", "a tool", "a road", "packaged food")
PARTS = ("leaf", "fruit", "stem", "flower", "whole plant")
SIGNS = ("green leaf without obvious damage", "brown spots on leaves", "yellowing leaves",
         "white powdery patches", "holes in leaves", "wilted leaves", "curled leaves",
         "insects on leaves", "winding trails on leaves", "dry brown leaf edges",
         "reddish leaf discoloration", "mottled leaves", "dark rotting tissue")
DISTRACTORS = ("ornamental flower", "houseplant", "weed", "wild tree", "grass")
NAMES = tuple(CROPS)+DISTRACTORS


def prompts():
    result = [("a photo of "+x,) for x in PLANT+OTHER]
    for name in NAMES:
        term = ALIASES.get(name, name)
        result.append((f"a photo of the leaves of a {term} plant",
                       f"a photo of a {term} plant growing on a farm",
                       f"a close up of a diseased {term} leaf"))
    result.extend(("a photo of a plant "+x,) for x in PARTS)
    result.extend(("a close up photo of "+x,) for x in SIGNS)
    return result


def unit(arr):
    arr = np.asarray(arr, dtype=np.float32)
    n = np.linalg.norm(arr, axis=-1, keepdims=True)
    if arr.shape[-1] != 512 or not np.isfinite(n).all() or np.any(n < 1e-7):
        raise ValueError("Invalid image or text features")
    return arr/n


def session(kind):
    import onnxruntime as ort
    opt = ort.SessionOptions()
    opt.intra_op_num_threads = 2
    opt.inter_op_num_threads = 1
    opt.add_session_config_entry("session.intra_op.allow_spinning", "0")
    return ort.InferenceSession(str(verified(kind+"_model_quantized.onnx")),
                                sess_options=opt, providers=["CPUExecutionProvider"])


def text_bank():
    from tokenizers import Tokenizer
    tokenizer = Tokenizer.from_file(str(verified("tokenizer.json")))
    model = session("text")
    groups = prompts()
    values = [item for group in groups for item in group]
    all_vectors = []
    tokenizer.enable_padding(pad_id=49407, pad_token="<|endoftext|>")
    for start in range(0, len(values), 12):
        rows = tokenizer.encode_batch(values[start:start+12])
        ids = np.array([r.ids for r in rows], dtype=np.int64)
        if ids.max() != 49407 or not np.all(ids[:,0] == 49406):
            raise ValueError("Unexpected tokenizer")
        all_vectors.extend(unit(model.run(["text_embeds"], {"input_ids":ids})[0]))
    result, start = [], 0
    for group in groups:
        result.append(np.mean(all_vectors[start:start+len(group)], axis=0))
        start += len(group)
    return unit(result)


def pixels(image):
    view = ImageOps.fit(image.convert("RGB"), (224,224), method=Image.Resampling.BICUBIC)
    data = np.asarray(view, np.float32)/255
    data -= [0.48145466, 0.4578275, 0.40821073]
    data /= [0.26862954, 0.26130258, 0.27577711]
    return np.ascontiguousarray(data.transpose(2,0,1)[None])


def scores(v):
    if v.shape != (len(prompts()),) or not np.isfinite(v).all():
        raise ValueError("Unexpected comparison output")
    a,b,c,d,e = np.split(v, np.cumsum(list(map(len,(PLANT, OTHER, NAMES, PARTS)))))
    def top(names, data):
        i,j = np.argsort(data)[-2:][::-1]
        return names[i], float(data[i]-data[j])
    return dict(domain=float(a.max()-b.max()), crop=top(NAMES,c),
                part=top(PARTS,d), sign=top(SIGNS,e))


@lru_cache(maxsize=1)
def engine():
    path = ROOT/"bank.f32"
    # Only reuse exact vectors for these prompts. Recompute on other hardware.
    digest = "d04d316eceb8161c81ef2d63de57a3665f631550e262ed8057428ca92ad75e75"
    identity = "649f22b21619ed662e7c660be793c7077728783234ecaf0657d859d2c8db0223"
    raw = b""
    if not path.is_symlink() and path.is_file() and path.stat().st_size == len(prompts())*512*4:
        raw = path.read_bytes()
    if sha256(raw).hexdigest()==digest and sha256(repr(prompts()).encode()).hexdigest()==identity:
        bank = np.frombuffer(raw, dtype="<f4").reshape(-1,512)
    else:
        bank = text_bank()
        if not path.exists() and sha256(bank.astype("<f4").tobytes()).hexdigest()==digest:
            try:
                with path.open("xb") as out:
                    out.write(bank.astype("<f4").tobytes())
            except OSError:
                pass
    model = session("vision")
    lock = Lock()

    def infer(image):
        with lock:
            vector = model.run(["image_embeds"], {"pixel_values":pixels(image)})[0]
        if vector.shape != (1,512):
            raise ValueError("Unexpected visual feature count")
        return scores(bank @ unit(vector[0]))
    return infer
