"""Post-selection, publisher-labelled PLDD-UP diagnostic. Never feed to fit/calibration."""
from hashlib import sha256
from pathlib import Path

from .crop3_sources import potato, PLDD
from .data import fingerprint

PINS={
    "EB":{1:"c5cf09404057f78130b31f9435aa70335716c351bc361ad2aeb740208b6249bb",
          10:"cd97ba574f074fc309d1e0993ee16a8bc8fee8eb4a346eca30b1404ddc464c2b"},
    "LB":{0:"2f10faedbed0e0101c6d5099a8fbebccbf61c55a0e3c55e08f76277a8eded134",
          4:"452dfaaa28cdeb5bad8fa16b155f8ad71012c241063a85dc6b58813ec41c6009",
          7:"848e9d33af0b76b554ae5626f3fc0d85e0090884dbc9404bdac51257f9d7b6e0",
          10:"00f51cf8cd6f3dc6c99064deb9dce374f3daed62bf39bd413cd2d1ca6b314791",
          14:"0f66f1cec8fa8edc32fff12da242cd1d2cfb2e86171557e087121d4ac89173e2",
          15:"99760aa18f1865c110a3ae2cba56c1d22a94345e1112bf2e72cc75787321d200"},
    "Healthy":{1:"2f50942512e193927a0adcc8913f1fa6c5f16c0e1d2bcabb57523c54f1e6763d",
               4:"a2b722b08b867b60e4cb8cd2dae9237cfc0ab8e16f2f395937772fcfe9d220ca",
               6:"fd1b4787a53baf2e43352589641d69e76bb961adf2324ab749374095d9b1c82b",
               12:"4fa6878ae67e4967488c452f3708c29da26e0a666e7f306215e117a2bd88628b",
               17:"ddc08123904f74e41adf1167cc4ec383f0f2e36287665bfb4eb0696f7ae66b3e"}
}


def field(root,aux):
    from .crop3_models import ROOT
    ROOT.mkdir(parents=True,exist_ok=True)
    folder=Path(root)/"data"/"field"
    folder.mkdir(parents=True,exist_ok=True)
    signatures=[r["dhash"] for r in aux]
    rows=[]
    for name,expected in PINS.items():
        for pin,(blob,label) in zip(expected.values(),potato(name,expected),strict=True):
            if sha256(blob).hexdigest()!=pin or label!=PLDD[name][-1]:
                raise ValueError("Changed PLDD input")
            path=folder/(pin+".jpg")
            if not path.exists():
                path.open("xb").write(blob)
            if sha256(path.read_bytes()).hexdigest()!=pin:
                raise ValueError("Changed field cache")
            _,dh=fingerprint(path)
            if any((dh^x).bit_count()<=6 for x in signatures):
                raise ValueError("Field leakage")
            signatures.append(dh)
            rows.append(dict(path="field/"+path.name,label=label.lower().replace(" ","_")))
    return rows
