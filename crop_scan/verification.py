"""Evidence checks on the pictured tissue. No cross-host diagnosis or model-written advice."""
from dataclasses import dataclass

from .advice import UNSURE
from .vision import CROPS, SIGNS

BEANS = {"Indian flat bean":"broad flat pods", "long bean":"long cylindrical pods"}
CLEAR = {SIGNS[0], "healthy central tissue", "normal colour variation"}
CONTEXT = CLEAR | {"shadows or glare", "parallel veins", "veins remain green",
                   "older leaves affected", "new leaves affected"}
UNCLEAR = "Visible condition uncertain"
NORMAL = "No obvious damage in this view"
MINOR = "Minor visible imperfections, cause unclear"
AFFECTED = "Visible damage or stress"
LIMITS = {"background only","lighting artefact","normal tissue","wrong tissue pattern",
          "blurry detail","pattern not distinctive"}


def bean_identified(crop, row):
    cues = set(row["cues"])
    return (BEANS[crop] in cues and len(cues & set(BEANS.values())) == 1
            and "short pods" not in cues and row["uncertainty"] == "limited"
            and bool(cues & {"trifoliate leaves","flowers","climbing habit"})
            and (row["part"] in {"whole plant","pod"} or "multiple distinct views" in cues))


def appearance(row):
    marks = set(row["signs"]) - CONTEXT
    state = row["appearance"]
    damage = row["damage"]
    if (row["uncertainty"] == "insufficient" or state == "unclear"
            or row["part"] == "unclear" or damage == "unclear"):
        return UNCLEAR
    if state == "normal":
        if (not marks and CLEAR.intersection(row["signs"]) and damage == "none obvious"
                and all(c["cause"] == "normal variation" for c in row["candidates"])):
            return NORMAL
        return UNCLEAR
    if not marks or damage == "none obvious" and state != "minor cosmetic":
        return UNCLEAR
    if (damage in {"none obvious","localized"} and marks <= {"isolated small blemish","holes in leaves"}
            and (state == "minor cosmetic" or "isolated small blemish" in marks
                 or CLEAR.intersection(row["signs"]))):
        return MINOR
    if (state == "minor cosmetic" or marks == {"isolated small blemish"}
            or (SIGNS[0] in row["signs"] and row["uncertainty"] != "limited")):
        return UNCLEAR
    if state == "possible disease":
        return "Possible disease or other stress"
    return AFFECTED


@dataclass(frozen=True)
class Pattern:
    hosts: tuple
    required: tuple
    excludes: tuple
    source: str
    check: str
    parts: tuple = ("leaf","whole plant")

    def evidence(self, crop, row, item):
        if crop not in self.hosts or row["part"] not in self.parts:
            return ()
        if (LIMITS | set(self.excludes)).intersection(item["against"]):
            return ()
        signs = set(row["signs"])
        # At least one discriminating feature must belong to this particular
        # hypothesis. Corroboration can come from the wider observation.
        for group in self.required:
            if set(group) <= signs and group[0] in item["support"]:
                return group
        return ()


SOLANUM = ("tomato","potato")
VEG = ("tomato","potato","okra","cucumber","brinjal","pea","bell pepper","chilli",*BEANS)
RINGS = (("concentric rings","brown spots on leaves"), ("concentric rings","coalescing dead patches"))
SPOT_LIMITS = ("no diagnostic rings","no lesions")
PATTERNS = {
    "Alternaria leaf spot": Pattern(("cotton","castor bean"), RINGS, SPOT_LIMITS, "{crop}",
        "Check older spots for target rings and areas merging together. Compare with other leaf spots."),
    "early blight": Pattern(SOLANUM, RINGS, SPOT_LIMITS, "early",
        "Inspect older foliage for target rings. Other spots can also turn brown."),
    "late blight": Pattern(SOLANUM, (("white underside growth","large irregular lesions"),),
        ("no lesions",), "late", "Check expanding lesion edges in damp weather. Seek prompt local review."),
    "Septoria leaf spot": Pattern(("tomato",), (("tiny dark dots in pale spots","small round lesions"),),
        ("no lesions",), "spot", "Magnify the pale centres. Other fungal and bacterial spots can overlap."),
    "Cercospora leaf spot": Pattern(("brinjal",), (("angular lesions","grey lesion centres"),),
        ("no lesions",), "brinjal", "Compare spot borders and grey centres with other leaf spots."),
    "leaf miner": Pattern(VEG, (("winding trails on leaves",), ("silvery mines","frass within tunnels"),
        ("fine dark tunnels","frass within tunnels")), ("no clear mines",), "mine",
        "Check for tunnels inside the leaf, especially a trail of debris. Surface scratches can mimic mines."),
    "aphids": Pattern(VEG+("cotton",), (("clusters of soft-bodied insects","sticky deposits"),
        ("clusters of soft-bodied insects","distorted new shoots"),
        ("clusters of soft-bodied insects","curled leaves")),
        ("no visible colonies","insect not visible"), "aphid",
        "Inspect new growth and undersides for live colonies. Whiteflies can also leave sticky deposits."),
    "cutworm": Pattern(VEG+("maize",), (("cut stem near soil","curled caterpillar"),),
        ("no cut stem","insect not visible"), "cut",
        "Inspect soil around newly cut seedlings at dusk. Leaf holes alone cannot identify a cutworm.",
        ("whole plant","stem")),
    "mites": Pattern(VEG, (("silk webbing","fine stippling"),), (), "mites",
        "Use a hand lens on the underside to check for mites. Look for fine webbing with speckling."),
    "yellow vein mosaic": Pattern(("okra",), (("yellow vein network","yellowing leaves"),
        ("yellow vein network","mottled leaves")), ("no vein pattern",), "okra",
        "Check new growth for a yellow network and inspect for whiteflies. Interveinal yellowing differs."),
    "powdery mildew": Pattern(("cucumber",), (("surface powder","white patches on several leaves"),),
        (), "mildew", "Check both surfaces for powdery colonies. Compare with residue on the surface."),
    "rust": Pattern(("maize",), (("rust pustules","orange raised spots"),), ("no lesions",), "rust",
        "Check both surfaces for raised pustules. Flat orange pigmentation is inconclusive."),
    "nitrogen deficiency": Pattern(("maize",), (("V-shaped yellowing from tip","older leaves affected"),),
        ("no leaf age context",), "npk", "Check older leaves for a V along the midrib and verify root health."),
    "potassium deficiency": Pattern(("maize",), (("marginal scorch","older leaves affected"),),
        ("no leaf age context",), "npk", "Check older leaf edges and soil moisture before testing tissue."),
    "magnesium deficiency": Pattern(("maize",), (("interveinal yellowing","older leaves affected","veins remain green"),),
        ("no leaf age context",), "mg", "Check for striping between green veins on older blades. Test tissue."),
}

# A blinded detail reading can confirm a pattern that the first reader only
# described broadly. It cannot invent a match without a compatible first sign.
DETAIL_RULES = (
    ("spot", "target rings inside brown lesions", {"brown spots on leaves","coalescing dead patches"},
     "early blight", "concentric rings"),
    ("spot","angular grey centred lesions", {"brown spots on leaves","angular lesions","grey lesion centres"},
     "Cercospora leaf spot","angular lesions","grey lesion centres"),
    ("spot","round pale spots with black dots", {"brown spots on leaves","small round lesions"},
     "Septoria leaf spot","tiny dark dots in pale spots","small round lesions"),
    ("spot","irregular wet lesion with white underside", {"large irregular lesions","water-soaked patches"},
     "late blight","large irregular lesions","white underside growth"),
    ("pest","serpentine tunnels within leaf", {"winding trails on leaves","frass within tunnels","silvery mines"},
     "leaf miner","winding trails on leaves"),
    ("pest","soft bodied colonies on shoots", {"clusters of soft-bodied insects","sticky deposits","distorted new shoots"},
     "aphids","clusters of soft-bodied insects","distorted new shoots"),
    ("pest","webbing with stippling", {"fine stippling","silk webbing"}, "mites","silk webbing","fine stippling"),
    ("pattern","yellow veins forming network", {"mottled leaves","yellowing leaves"},
     "yellow vein mosaic","yellow vein network"),
)


def interpret(row, detail):
    health = appearance(row)
    if not detail:
        return UNCLEAR if health==NORMAL else health
    other = detail["surface"]
    if (health == NORMAL and (other != "clear" or detail["focus"] != "well resolved")
            or other=="clear" and health != NORMAL
            or other=="injured" and health==MINOR
            or other=="cosmetic only" and health not in {MINOR,UNCLEAR}
            or detail["focus"]=="obscured"):
        return UNCLEAR
    return health


def ranked(crop, row, detail):
    if crop not in CROPS or row["uncertainty"]=="insufficient":
        return
    candidates = {c["cause"]:c for c in row["candidates"]}
    extended = {}
    if detail and detail["focus"]=="well resolved" and detail["surface"]=="injured":
        for field, value, signs, key, *support in DETAIL_RULES:
            if key=="early blight" and crop in {"cotton","castor bean"}:
                key = "Alternaria leaf spot"
            if detail[field]==value and signs.intersection(row["signs"]):
                extended[key] = support
                candidates.setdefault(key,dict(cause=key,support=[],against=[]))
    for key,item in candidates.items():
        rule = PATTERNS.get(key)
        if not rule:
            continue
        extra = extended.get(key, [])
        combined = dict(row,signs=row["signs"]+extra)
        group = rule.evidence(crop,combined,dict(item,support=item["support"]+extra))
        if not group:
            continue
        if detail:
            fields = [field for field,_,_,candidate,*_ in DETAIL_RULES if candidate==key]
            if key=="Alternaria leaf spot":
                fields=["spot"]
            if any(detail[field]=="absent" for field in fields):
                continue
        yield key, rule, group, item["against"]


def guidance(crop, signs, health):
    """Symptom-dependent next steps survive even when no hypothesis is verified."""
    signs = set(signs)
    if health == NORMAL:
        return ("This view cannot exclude early or hidden injury. Check new growth and leaf undersides.",
                "Compare the same leaf in even light tomorrow. Avoid preventive spraying on this evidence.",
                "Keep a dated view of new growth for comparison.", ())
    if health == UNCLEAR and not signs - CONTEXT:
        return ("No distinctive injury resolved. This view cannot rule out a problem elsewhere.",
                "Inspect the whole plant and compare both surfaces in even daylight before acting.",
                "Check again for new marks or changes in colour.", ())
    if health == MINOR:
        return ("Small marks may reflect physical wear or limited feeding.",
                "Recheck the same marks in daylight for fresh edges or enlargement.",
                "Compare with undamaged leaves before intervening.", ())
    if signs & {"winding trails on leaves","frass within tunnels","silvery mines"}:
        return ("Look for debris in tunnels within the leaf. Compare with surface scratches and tears.",
                "Photograph the full length of the trail with light behind the leaf.",
                "Check new leaves for fresh trails before deciding on controls.", ("mine",))
    if signs & {"ragged chewing","holes in leaves","missing leaf margins","cut stem near soil"}:
        return ("Compare chewing, torn tissue and natural leaf lobes. Holes alone cannot identify the insect.",
                "Inspect undersides and look around the stem at soil level near dusk. Photograph any larvae.",
                "Check seedlings for new cuts and compare neighbouring rows.", ("cut",))
    if signs & {"yellow green mosaic","yellow vein network","distorted new shoots","puckered tissue","curled leaves"}:
        refs = ["aphid"]
        if crop=="okra":
            refs.append("okra")
        if crop=="cucumber":
            refs.append("virus")
        return ("Viral-like changes can overlap with feeding or nutrient stress. Check which veins change colour.",
                "Look for colonies under young leaves and compare new growth on nearby plants.",
                "Record the affected rows and whether distortion persists in new leaves.", tuple(refs))
    if signs & {"marginal scorch","interveinal yellowing","purple blades","V-shaped yellowing from tip",
                "uniform yellowing","reddish leaf discoloration","yellowing leaves"} and "brown spots on leaves" not in signs:
        return ("Water stress, root injury and nutrient problems can overlap. Colour alone cannot separate them.",
                "Compare young and old leaves. Check root-zone moisture and ask about a soil and tissue test.",
                "Track recent irrigation, drainage and inputs by plot.", ("stress","mg","npk") if crop=="maize" else ("soil",))
    if signs & {"brown spots on leaves","coalescing dead patches","large irregular lesions","grey lesion centres"}:
        refs = {"tomato":("spot","early","late"),"potato":("early","late")}.get(crop,())
        if crop in {"brinjal","cotton","castor bean"}:
            refs=(crop,)
        return ("Spots may be infectious or due to injury. Compare centres, borders and the underside in sharp focus.",
                "Photograph individual spots beside a scale. Record if wet weather preceded enlargement.",
                "If tomato leaf spot is confirmed, limit soil splash and water at the base." if crop=="tomato"
                else "Check for expanding patches or premature leaf loss.", refs)
    return ("A physical mark, stress or a pest may look similar in one view.",
            "Compare both sides of the leaf and photograph any recurring pattern in even daylight.",
            "Monitor new growth and record changes on adjacent plants.", ())


def comparison(crop, signs, keys):
    """Explicit missing discriminators, kept outside the ranked assessment."""
    marks = set(signs)
    if keys:
        return ""
    if "brown spots on leaves" in marks:
        if crop in {"cotton","castor bean"}:
            return "To check for Alternaria, photograph any concentric rings inside the spots."
        if crop=="brinjal":
            return "To check for Cercospora, show whether the lesions are angular with grey centres."
        if crop in SOLANUM:
            return ("Check for target rings on older leaves versus pale growth under wet expanding areas "
                    "to help distinguish early and late blight.")
    if crop=="okra" and marks & {"mottled leaves","yellow green mosaic","yellowing leaves"}:
        return "For yellow vein mosaic, check whether the veins themselves form a yellow network."
    if crop=="maize" and marks & {"interveinal yellowing","yellowing leaves","marginal scorch","purple blades"}:
        return ("Compare older and younger blades. Edge scorch, a V from the tip and stripes between green "
                "veins merit different nutrient checks. Confirm with soil or tissue analysis.")
    if "curled leaves" in marks and crop in VEG:
        return "For aphids, look for clusters of soft-bodied insects under the leaves and on new shoots."
    return ""


def reconcile_mines(crop,row,detail):
    """A negative reading remains visible. Resolve only independently detailed mines."""
    if not (crop in VEG and row["part"]=="leaf" and row["uncertainty"]=="limited"
            and {"winding trails on leaves","silvery mines"} <= set(row["signs"])
            and detail and detail["surface"]=="injured" and detail["focus"]=="well resolved"
            and detail["pest"]=="serpentine tunnels within leaf"):
        return row
    candidates=[]
    for item in row["candidates"]:
        if (item["cause"]=="leaf miner" and "no clear mines" in item["against"]
                and set(item["against"]) <= {"no clear mines","insect not visible","no leaf age context",
                                              "no corroborating view"}
                and {"winding trails on leaves","silvery mines"} <= set(item["support"])):
            item=dict(item,against=[a for a in item["against"] if a!="no clear mines"])
            row=dict(row,disputed_mine=True)
        candidates.append(item)
    return dict(row,candidates=candidates)


def verify(crop, row, detail, spreading, health, severe):
    alternative, manage, prevent, sources = guidance(crop,row["signs"],health)
    refs = ["expert","soil",*sources]
    matches = [] if health in {NORMAL,MINOR,UNCLEAR} else list(ranked(crop,row,detail))[:3]
    reasons = []
    keys = []
    for cause,rule,group,against in matches:
        refs.append(rule.source.format(crop=crop))
        keys.append(cause)
        line = f"Possible {cause} fits {crop} with " + " and ".join(group) + "."
        if against:
            line += " Limits include " + ", ".join(against) + "."
        reasons.append(line+" "+rule.check)
    if row.get("disputed_mine"):
        reasons.append("The first reading questioned whether mines were clear. A separate reading found "
                       "internal tunnels. Confirm the trail with backlighting before acting.")
    if not matches:
        if health == UNCLEAR:
            reasons.append("Foreground injury is unresolved. Retake before drawing conclusions.")
        elif health != NORMAL:
            reasons.append("The visible pattern does not distinguish a specific cause for this crop.")
        conflicts = list(dict.fromkeys(s for c in row["candidates"] for s in c["against"]))
        if conflicts and health != NORMAL:
            reasons.append("The first reading flagged "+", ".join(conflicts[:3])+".")
    if detail:
        extra = [detail[k] for k in ("spot","pest","pattern") if detail[k] not in {"absent","unclear","other"}]
        conflicts = {a for c in row["candidates"] for a in c["against"]}
        if (("no clear mines" in conflicts and detail["pest"]=="serpentine tunnels within leaf")
                or ("no diagnostic rings" in conflicts and detail["spot"]=="target rings inside brown lesions")
                or ("no visible colonies" in conflicts and detail["pest"]=="soft bodied colonies on shoots")):
            reasons.append("The readings disagree on a defining feature. Check a sharp close-up.")
        reasons.append("Second reading of the same tissue: "+detail["surface"]+", "+detail["focus"]+
                       (", "+", ".join(extra) if extra else "")+".")
    if len(keys)>1 and "mixed signs" in {a for c in row["candidates"] for a in c["against"]}:
        alternative += " More than one process may be present."
    risk = UNSURE
    basis = "A photo alone does not establish urgency"
    if spreading or severe or "late blight" in keys:
        risk = "High"
        basis = ("Reported rapid spread" if spreading else "Extensive visible damage" if severe
                 else "Potentially fast-moving blight pattern")
        manage = "Seek prompt local review. "+manage
    elif keys:
        risk,basis = "Moderate","A specific pattern warrants timely expert review"
    if risk != "High" and keys and keys[0]=="leaf miner":
        manage = "Inspect fresh leaves for new mines. Ask about conserving parasitic wasps."
        prevent = "Monitor seedlings and avoid unnecessary insecticide applications."
    elif risk != "High" and keys and keys[0]=="aphids":
        manage = "Inspect new shoots for live colonies and preserve predators such as lady beetles."
        prevent = "Check adjacent plants and avoid excess nitrogen."
    needs = list(row["need"])
    if crop == UNSURE and ("trifoliate leaves" in row["cues"] or row["crop"] in BEANS):
        needs = ["whole plant","pod shape","flowers",*needs]
    if not needs:
        needs = ["leaf underside","whole plant"]
    check = comparison(crop,row["signs"],keys)
    if check and health not in {NORMAL,MINOR}:
        if crop in {"cotton","castor bean","brinjal","okra"}:
            refs.append(crop)
        if crop in SOLANUM:
            refs.extend(["early","late"])
        if crop=="maize":
            refs.extend(["mg","npk"])
        if "curled leaves" in row["signs"]:
            refs.append("aphid")
        reasons.append(check)
    reason = " ".join(reasons)
    request = "Useful next evidence: "+", ".join(dict.fromkeys(needs))+"."
    title = "Possible "+keys[0] if keys else UNSURE
    return (title,alternative,manage,prevent,risk,basis,tuple(dict.fromkeys(refs))), (tuple(keys),reason,request)
