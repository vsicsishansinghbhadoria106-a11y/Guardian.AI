"""Reviewed visual differentials and low-risk checks. No provider-generated treatments."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Source:
    title: str
    publisher: str
    url: str
    scope: str
    reviewed: str = "2027-01-02"


UMN = "https://extension.umn.edu/agriculture/specialty-crops/vegetable-farming/disease-management/"
UC = "https://ipm.ucanr.edu/home-and-landscape/"
US = "US extension. Visual clues and non-chemical principles only."
TNAU = "https://agritech.tnau.ac.in/crop_protection/"
INDIA = "India. Symptom comparison only. Consult local extension for management."
SOURCES = {
    "rust": Source("Maize rust", "Tamil Nadu Agricultural University", TNAU+"maize_disease_new/maize_4.html", INDIA),
    "mg": Source("Magnesium deficiency in maize", "Tamil Nadu Agricultural University",
        "https://agritech.tnau.ac.in/agriculture/plant_nutri/maize/maiz_magnesium.html", INDIA),
    "npk": Source("Potassium deficiency symptoms in corn", "Iowa State University Extension",
        "https://crops.extension.iastate.edu/encyclopedia/potassium-deficiency-symptoms-corn", US),
    "stress": Source("Scouting for nutrient deficiencies", "University of Minnesota Extension",
        "https://blog-crop-news.extension.umn.edu/2021/06/scouting-for-nutrient-deficiencies-in.html", US),
    "cut": Source("Cutworms", "University of Minnesota Extension",
        "https://extension.umn.edu/garden-and-home/yard-and-garden/yard-and-garden-insects/cutworms", US),
    "mites": Source("Web-spinning mites", "Utah State University Extension",
        "https://extension.usu.edu/planthealth/research/web-spinning-mites", US),
    "mildew": Source("Powdery mildew of cucurbits", "University of Minnesota Extension",
        UMN.replace("disease-management/","disease-and-insect-management/")+"powdery-mildew-of-cucurbits", US),
    "virus": Source("Cucurbit viruses", "University of Minnesota Extension", UMN+"cucurbit-viruses", US),
    "cotton": Source("Cotton Alternaria leaf blight", "Tamil Nadu Agricultural University",
        TNAU+"cotton_diseases/cotton_d6.html", INDIA),
    "castor bean": Source("Castor Alternaria leaf spot", "Tamil Nadu Agricultural University",
        TNAU+"castor_diseases/castor_d2.html", INDIA),
    "brinjal": Source("Brinjal Cercospora leaf spot", "Tamil Nadu Agricultural University",
        TNAU+"brinjal_diseases_2.html", INDIA),
    "okra": Source("Bhendi yellow vein mosaic", "Tamil Nadu Agricultural University",
        TNAU+"bhendi_diseases_4.html", INDIA),
    "expert": Source("Kisan Sarathi", "Press Information Bureau",
        "https://www.pib.gov.in/FactsheetDetails.aspx?Id=150641&lang=8&reg=20", "India. Local advisory and KVK referral."),
    "soil": Source("Soil Health Card Scheme", "Press Information Bureau",
        "https://www.pib.gov.in/PressNoteDetails.aspx?ModuleId=3&NoteId=159690&lang=8&reg=20",
        "India. Use plot-specific soil tests for nutrient decisions."),
    "spot": Source("Tomato leaf spot diseases in the home garden", "University of Minnesota Extension",
        "https://extension.umn.edu/garden-and-home/yard-and-garden/yard-and-garden-problems/tomato-leaf-spot-diseases", US),
    "early": Source("Early blight in tomato and potato", "University of Minnesota Extension",
        UMN+"early-blight-in-tomato-and-potato", US),
    "late": Source("Late blight of tomato and potato", "University of Minnesota Extension", UMN+"late-blight", US),
    "aphid": Source("Aphids", "University of California IPM", UC+"aphids/", US),
    "scout": Source("Scouting and Identifying Tomato Diseases", "Penn State Extension",
        "https://extension.psu.edu/scouting-and-identifying-tomato-diseases", US),
    "mine": Source("Vegetable leafminers", "University of California IPM", UC+"vegetable-leafminers/", US),
}
UNSURE = "Unable to determine"
LIMIT = ("Educational photo assessment. A visible pattern cannot confirm a cause, whole-plant health "
         "or field losses. Verify with a local agricultural specialist before treatment.")
NEXT = ("Photograph the whole plant, both leaf surfaces and a close-up in daylight. Compare nearby "
        "plants and note onset, rain, irrigation and recent applications.")
REFERRAL = ("Contact your district Krishi Vigyan Kendra (KVK) if damage spreads, plants collapse "
            "or the cause is unclear. Share dated photos and the crop history.")
SOIL = ("No fertilizer recommendation from this photo. Review a plot-specific soil test or Soil "
        "Health Card with a local adviser before changing nutrients.")


def review(crop, signs, spreading, extensive):
    """Names of possible causes always require a specific compatible observation."""
    s = set(signs)
    refs = ["expert","soil"]
    condition = UNSURE
    differential = "No specific cause established. Check both leaf surfaces and the pattern across plants."
    manage = "Confirm the cause with a local adviser before intervention. No spray or product is recommended."
    prevent = "Monitor new growth and nearby plants. Keep a dated record of changes."
    urgency = "High" if spreading or extensive else UNSURE
    basis = ("Reported rapid spread" if spreading else "Extensive visible damage" if extensive
             else "A photo alone does not establish urgency")
    if "winding trails on leaves" in s and crop in {"tomato","pea","long bean","Indian flat bean","cucumber"}:
        condition = "Possible leaf miner damage"
        differential = "Look for tunnels within leaf tissue. Open holes alone cannot identify a miner."
        manage = "Inspect young leaves for new mines. Ask about conserving natural enemies such as parasitic wasps."
        prevent = "Monitor vulnerable seedlings and avoid unnecessary insecticide applications."
        refs.append("mine")
    elif "clusters of soft-bodied insects" in s:
        condition = "Possible aphids"
        differential = "Look for colonies under leaves and on new shoots. Curling alone is inconclusive."
        manage = "Inspect leaf undersides. Preserve beneficial predators such as lady beetles."
        prevent = "Check adjacent shoots for new colonies and avoid excessive nitrogen."
        refs.append("aphid")
    elif crop in {"tomato","potato"} and s & {"large irregular lesions","brown spots on leaves",
                                             "concentric rings","tiny dark dots in pale spots"}:
        refs.extend(["early","late"])
        differential = ("Target-like rings on older foliage suggest early blight. Large dark patches with "
                        "pale margins and white growth in damp weather raise concern for late blight.")
        if {"large irregular lesions","white underside growth"} <= s:
            condition = "Possible late blight"
            differential += " The water mold Phytophthora infestans can spread rapidly. Seek prompt confirmation."
            urgency, basis = "High","Potentially fast-moving blight pattern"
        elif "concentric rings" in s and "brown spots on leaves" in s:
            condition = "Possible early blight"
            differential += " Alternaria species are possible. Confirm the pattern on older leaves."
        elif crop == "tomato" and "tiny dark dots in pale spots" in s:
            differential += " Dark dots need close inspection before attributing them to Septoria."
            refs.append("scout")
        if crop == "tomato":
            refs.append("spot")
            differential += " Septoria and bacterial spots can look similar. Check fruit and lower leaves."
            manage = "If tomato leaf spot is confirmed, water at soil level and reduce soil splash with mulch."
            prevent = "Use support to keep tomato foliage off the ground and avoid wetting leaves."
    elif "brown spots on leaves" in s and crop in {"cotton","castor bean","brinjal"}:
        refs.append(crop)
        if crop == "brinjal":
            differential = ("Compare with Cercospora leaf spot. Look for angular patches turning grey-brown "
                            "at the centre. Brown spots alone are insufficient.")
        else:
            differential = ("Compare with Alternaria. Check older spots for distinct rings. "
                            "A close-up is needed to distinguish other leaf spots or injury.")
            if "concentric rings" in s:
                condition = "Possible Alternaria leaf spot"
        prevent = "Check for expanding patches and premature leaf drop. Photograph changes before treatment."
    elif crop == "okra" and {"yellowing leaves","mottled leaves"} <= s:
        refs.append("okra")
        differential = ("Check whether yellowing follows the entire vein network as in yellow vein mosaic. "
                        "Look for whiteflies. Mottling alone cannot confirm a virus or nutrient problem.")
    elif s & {"insects on leaves","holes in leaves","curled leaves"}:
        differential = "Check for feeding and physical tears. Inspect leaf undersides for insect colonies before acting."
        refs.append("aphid")
    elif s & {"yellowing leaves","mottled leaves","reddish leaf discoloration","wilted leaves"}:
        differential = ("Check soil moisture, recent inputs and whether older or younger leaves changed first. "
                        "Discoloration cannot establish a nutrient deficiency or infection.")
    if crop == "cotton" and "reddish leaf discoloration" in s:
        differential += " Reddening describes a color change. Its cause needs a field assessment."
    if condition == UNSURE and "holes in leaves" in s and not s & {"brown spots on leaves","mottled leaves"}:
        differential = ("Check for chewing damage, physical tears and insects on both sides of the leaf. "
                        "Holes alone cannot identify a pest.")
    if urgency == UNSURE and condition != UNSURE:
        urgency, basis = "Moderate","A specific pattern warrants timely expert review"
    if urgency == "High":
        manage = "Seek prompt local review. "+manage
    return condition, differential, manage, prevent, urgency, basis, tuple(refs)
