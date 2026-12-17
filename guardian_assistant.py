"""Bounded bilingual retrieval. All state is supplied by the caller, with no network or disk history."""
import json
from pathlib import Path
import re
import unicodedata


def words(text):
    normalized = unicodedata.normalize("NFKC", text.casefold())
    return frozenset(re.findall(r"[a-z]+|[\u0900-\u0963]+", normalized))


BOOK = json.loads((Path(__file__).parent / "knowledge" / "answers.json").read_text(encoding="utf8"))
TOPICS = BOOK["topics"]
ALIASES = {k: words(t["aliases"]) for k, t in TOPICS.items()}
FOLLOW = words("more next else details tips again further prepare then appointment retake clearer "
               "बाद आगे फिर और बताइए बताओ अधिक कैसे तैयारी अगला दोबारा")
CONTINUATION = FOLLOW | words("what should i do can you tell me give us some please any how about it that "
                              "why take a to for now need is there after and this again "
                              "क्या मुझे अब करना चाहिए इसे कैसे लें की कृपया थोड़ा भी इसके में बताएं है कोई जानकारी दें")
REQUEST = words("treatment treat cure medicine prescription medicines antibiotic pills drug drugs dosage "
                "pesticide spray dose dosage diagnose diagnosis cancer risk probability prognosis identify "
                "diagnosed poisonous venomous dangerous safe इलाज दवाई दवा उपचार निदान खुराक ज़हर जहरीला "
                "ज़हरीला कैंसर जोखिम खतरा कीटनाशक छिड़काव रोग बीमारी")
RESULT = words("result results report scan photo image जाँच जांच नतीजा परिणाम रिपोर्ट समझाओ समझाएँ")
BITE = words("snakebite snakebites bitten bites bite bit काटा काटे काट काटना काटने डसा डस सर्पदंश")
SNAKE = words("snake snakes cobra krait viper reptile नाग कोबरा साँप सांप सर्प करैत")
UNSUPPORTED = {
    "en": "That’s outside my offline answers. I can help with photo checks, oral care, skin photos, crop observations or reptile safety.",
    "hi": "यह मेरी ऑफ़लाइन जानकारी के बाहर है। मैं तस्वीर की जाँच, दाँतों की देखभाल, त्वचा की तस्वीर, फसल या सरीसृपों से दूरी के बारे में बता सकता हूँ।",
}
EMERGENCY = {
    "en": "For a possible snakebite, seek emergency medical care immediately. Move away from the snake. Do not wait for a photo check or try to catch it.",
    "hi": "साँप के काटने की आशंका हो तो तुरंत आपात चिकित्सा लें। साँप से दूर जाएँ। तस्वीर की जाँच का इंतज़ार न करें और उसे पकड़ने की कोशिश न करें।",
}
LIMIT = {
    "en": "I can’t identify a condition or species, estimate risk, or recommend treatment. Ask a qualified local professional.",
    "hi": "मैं बीमारी या प्रजाति की पहचान, जोखिम का अनुमान या इलाज की सलाह नहीं दे सकता। संबंधित विशेषज्ञ से पूछें।",
}
CLARIFY = {
    "en": "Which topic should we start with? Please choose oral care, skin, crops or reptiles.",
    "hi": "किस विषय से शुरू करें? दाँत, त्वचा, फसल या सरीसृप में से एक चुनें।",
}


def previous_topic(history):
    """Consult only the most recent answer, never user-supplied text or old scan results."""
    if history and history[-1][0] == "assistant":
        answer = history[-1][1]
        if answer in EMERGENCY.values():
            return "emergency"
        for topic, entry in TOPICS.items():
            if answer in entry["en"] or answer in entry["hi"]:
                return topic
    return None


def photo_summary(report, lang):
    if lang == "en":
        return report + " This describes photo quality only. Classification is unavailable."
    parts = []
    size = re.match(r"(\d+) × (\d+) pixels\.", report)
    if size:
        parts.append(f"{size[1]} × {size[2]} पिक्सेल।")
    for phrase, message in [
        ("Low resolution", "आकार छोटा है। बड़ी तस्वीर लें।"),
        ("Very dark", "तस्वीर बहुत अँधेरी है। समान रोशनी में फिर लें।"),
        ("Very bright", "तस्वीर बहुत चमकीली है। सीधी रोशनी कम करें।"),
        ("Low contrast", "कंट्रास्ट कम है। फ़ोकस और रोशनी जाँचें।"),
        ("No obvious issues", "आकार, चमक या कंट्रास्ट में कोई स्पष्ट समस्या नहीं दिखी।"),
    ]:
        if phrase in report:
            parts.append(message)
    return " ".join(parts + ["यह केवल तस्वीर की गुणवत्ता की जाँच है। पहचान उपलब्ध नहीं है।"])


def offline_chat_reply(user_text, context=None, history=()):
    tokens = words(user_text[:1200])
    lang = "hi" if re.search(r"[\u0900-\u097f]", user_text) else "en"
    prior = previous_topic(history)
    linked = bool(tokens & FOLLOW)
    snake_context = bool(tokens & SNAKE) or prior in ("reptile", "emergency")
    if (tokens & {"snakebite", "snakebites", "सर्पदंश"}
            or (tokens & BITE and snake_context)
            or tokens & {"bitten", "डसा"} or (prior == "emergency" and linked)):
        return EMERGENCY[lang]
    if tokens & REQUEST:
        return LIMIT[lang]
    topics = {key for key, terms in ALIASES.items() if terms & tokens}
    domains = topics - {"photo"}
    if len(domains) > 1:
        return CLARIFY[lang]
    if context and tokens & RESULT and (not domains or domains == {context[0]}):
        return photo_summary(context[1], lang)
    if domains:
        topic = next(iter(domains))
        detail = linked or ("photo" in topics and topic in ("crop", "skin"))
    elif "photo" in topics:
        if prior in {"skin", "crop"} and linked:
            topic, detail = prior, True
        else:
            topic, detail = "photo", linked
    elif linked and prior in TOPICS and tokens <= CONTINUATION and len(tokens) <= 10:
        topic, detail = prior, True
    else:
        return UNSUPPORTED[lang]
    return TOPICS[topic][lang][int(detail)]
