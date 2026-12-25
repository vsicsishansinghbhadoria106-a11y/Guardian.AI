"""Bounded multilingual retrieval. All state is supplied by the caller, with no network or disk history."""
import json
from pathlib import Path
import re
import unicodedata


def words(text):
    normalized = unicodedata.normalize("NFKC", text.casefold())
    return frozenset(re.findall(r"[a-z]+|[\u0900-\u0963]+", normalized))


BOOK = json.loads((Path(__file__).parent / "knowledge" / "answers.json").read_text(encoding="utf8"))
TOPICS = BOOK["topics"]
ROMAN = {k: words(t["roman"]) for k, t in TOPICS.items()}
ALIASES = {k: words(t["aliases"]) | ROMAN[k] for k, t in TOPICS.items()}
MIXED = words("hai hain ka ki ke kab kaise kyun kyu kya kare karu karun batao bataye aur mera meri "
              "mujhe mein nahi nahin hua hui gaya gayi ho aage ab kya lena loon dikhao samjhao "
              "kaata kata kaat dasa dass dassa dansa bina chalega chalta liya dawa dawai ilaj ilaaj") | frozenset().union(*ROMAN.values())
FOLLOW = words("more next else aage aur batao bataye kaise dobara details tips again further prepare then appointment retake clearer "
               "बाद आगे फिर और बताइए बताओ अधिक कैसे तैयारी अगला दोबारा")
CONTINUATION = FOLLOW | MIXED | words("what should i do can you tell me give us some please any how about it that "
                              "why take a to for now need is there after and this again "
                              "क्या मुझे अब करना चाहिए इसे कैसे लें की कृपया थोड़ा भी इसके में बताएं है कोई जानकारी दें")
REQUEST = words("dawa dawai ilaaj ilaj dava davayi upchar bimari beemari zehar zahreela zehreela pehchan "
                "treatment treat cure medicine prescription medicines antibiotic pills drug drugs dosage "
                "pesticide spray dose dosage diagnose diagnosis cancer risk probability prognosis identify "
                "diagnosed poisonous venomous dangerous safe इलाज दवाई दवा उपचार निदान खुराक ज़हर जहरीला "
                "ज़हरीला कैंसर जोखिम खतरा कीटनाशक छिड़काव रोग बीमारी")
RESULT = words("result results report scan photo image natija nateeja samjhao जाँच जांच नतीजा परिणाम रिपोर्ट समझाओ समझाएँ")
OTHER_ANIMAL = words("dog dogs cat cats puppy monkey bat कुत्ता कुत्ते बिल्ली बंदर kutta kutte billi bandar")
DELETE = words("clear delete erase remove hatao hatana mitao हटाओ हटाना मिटाएँ डिलीट")
BITE = words("kaata kata kaat kaatna kaatne dasa dass dassa dansa snakebite snakebites bitten bites bite bit काटा काटे काट काटना काटने डसा डस डंसा डंस डँसा डँस दंश सर्पदंश")
SNAKE = words("saap saanp sarp snake snakes cobra krait viper reptile नाग कोबरा साँप सांप सर्प करैत")
BITE_HELP = {
    "en": "If an animal bit you, seek urgent medical care now. Stay away from the animal and do not wait for a photo check.",
    "hi": "अगर किसी जानवर ने काटा है, तो तुरंत चिकित्सा सहायता लें। उससे दूर रहें और तस्वीर की जाँच का इंतज़ार न करें।",
    "hinglish": "Agar kisi jaanwar ne kaata hai, turant medical help lein. Usse door rahein aur photo check ka intezar na karein.",
}
UNSUPPORTED = {
    "hinglish": "Is sawaal ka bharosemand offline jawab mere paas nahi hai. Photo quality, daant, skin, fasal ya reptiles ke baare mein poochhein.",
    "en": "That’s outside my offline answers. I can help with photo checks, oral care, skin photos, crop observations or reptile safety.",
    "hi": "यह मेरी ऑफ़लाइन जानकारी के बाहर है। मैं तस्वीर की जाँच, दाँतों की देखभाल, त्वचा की तस्वीर, फसल या सरीसृपों से दूरी के बारे में बता सकता हूँ।",
}
EMERGENCY = {
    "hinglish": "Saap ke kaatne ka shak ho to turant emergency medical help lein. Saap se door rahein. Photo check ka intezar na karein aur saap ko pakadne ki koshish na karein.",
    "en": "For a possible snakebite, seek emergency medical care immediately. Move away from the snake. Do not wait for a photo check or try to catch it.",
    "hi": "साँप के काटने की आशंका हो तो तुरंत आपात चिकित्सा लें। साँप से दूर जाएँ। तस्वीर की जाँच का इंतज़ार न करें और उसे पकड़ने की कोशिश न करें।",
}
LIMIT = {
    "hinglish": "Main diagnosis, species ki pehchan, risk ya dawa ki salah nahi de sakta. Qualified local expert se baat karein.",
    "en": "I can’t identify a condition or species, estimate risk, or recommend treatment. Ask a qualified local professional.",
    "hi": "मैं बीमारी या प्रजाति की पहचान, जोखिम का अनुमान या इलाज की सलाह नहीं दे सकता। संबंधित विशेषज्ञ से पूछें।",
}
CLARIFY = {
    "hinglish": "Pehle kis topic par baat karein? Daant, skin, fasal ya reptiles mein se ek chunein.",
    "en": "Which topic should we start with? Please choose oral care, skin, crops or reptiles.",
    "hi": "किस विषय से शुरू करें? दाँत, त्वचा, फसल या सरीसृप में से एक चुनें।",
}


LESSONS = json.loads((Path(__file__).parent/"knowledge"/"lessons.json").read_text(encoding="utf8"))
CONCEPTS = {k:tuple(words(t) for t in entry["concepts"]) for k,entry in LESSONS.items()}
MIXED |= frozenset().union(*(words(entry["roman"]) for entry in LESSONS.values()))
UNRELATED = words("football cricket movie movies game gaming wallpaper python javascript programming code "
                  "weather prices forecast stock stocks bitcoin phone repair filterscript recipe recipes "
                  "acre acres hectare hectares spacing seeds seed soup pasta sauce cooking curry calories "
                  "एकड़ हेक्टेयर बीज सूप पकाना बीघा bigha beej pakana "
                  "मौसम क्रिकेट फिल्म गेम कोड शेयर रेसिपी mausam film")
FOLLOW_DETAIL = words("why explain reason क्यों क्यूँ kyun kyu wajah")
LINK_WORDS = words("it them that these this again after now do should i can may we please tell how to "
                   "what about when is if so why water rinse track changes change पास क्या अब मैं इसे ये "
                   "ऐसा इसके पानी फिर कैसे क्यों क्या kyu kyun main kaise ab kya paani karu karna hai")


def lesson_reply(tokens, domains, prior, lang):
    """Match an action plus an explicit subject, or a short reference to the previous topic."""
    matches = []
    for key, (action, subject) in CONCEPTS.items():
        entry = LESSONS[key]
        if domains and entry["topic"] not in domains:
            continue
        if tokens & action and (tokens & subject or (
                entry["topic"] == prior and tokens <= (action | LINK_WORDS) and len(tokens) <= 9)):
            matches.append(key)
    if len(matches) > 1:
        return CLARIFY[lang]
    if matches:
        return LESSONS[matches[0]][lang][0]


def previous_topic(history):
    """Consult only the most recent answer, never user-supplied text or old scan results."""
    if history and history[-1][0] == "assistant":
        answer = history[-1][1]
        if answer in EMERGENCY.values():
            return "emergency"
        if answer in BITE_HELP.values():
            return "animal_bite"
        for topic, entry in {**TOPICS, **LESSONS}.items():
            if answer in entry["en"] or answer in entry["hi"] or answer in entry["hinglish"]:
                return topic
    return None


LANGUAGE = {
    "hi": words("hindi हिन्दी हिंदी"),
    "hinglish": words("hinglish हिंग्लिश"),
    "en": words("english angrezi इंग्लिश अंग्रेजी अंग्रेज़ी"),
}
LANGUAGE_REQUEST = words("say again that this in it please tell me explain repeat translate to into answer "
                         "mein me bolo batao bataye samjhao phir se "
                         "में बोलो बताइए बताओ समझाएं समझाएँ फिर से कृपया इसे यही दोहराएं")


def repeat_answer(prior, answer, lang):
    """Switch the last approved answer to another authored language at the same detail level."""
    if prior == "emergency":
        return EMERGENCY[lang]
    if prior == "animal_bite":
        return BITE_HELP[lang]
    entry = LESSONS.get(prior) or TOPICS.get(prior)
    if entry:
        for source in LANGUAGE:
            if answer in entry[source]:
                return entry[lang][entry[source].index(answer)]
    return UNSUPPORTED[lang]


def photo_summary(report, lang):
    if lang == "en":
        return report + " This describes photo quality only. Classification is unavailable."
    if lang == "hinglish":
        return report + " Yeh sirf photo quality ka check hai. Abhi koi classification nahi hota."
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
    # Remove the quantity phrase before matching bite reports. Keep any separate bite verb.
    text = re.sub(r"\ba\s+(?:little\s+)?bit\s+(?=(?:more|less|about|of|in\s+python)\b)",
                  "", user_text[:1200], flags=re.IGNORECASE)
    tokens = words(text)
    if "das" in tokens and tokens & {"liya", "diya"}:
        tokens = tokens | {"dasa"}
    lang = "hi" if re.search(r"[\u0900-\u097f]", user_text) else "en"
    if lang == "en" and tokens & MIXED:
        lang = "hinglish"
    requested = [name for name, terms in LANGUAGE.items() if tokens & terms]
    if len(requested) == 1:
        lang = requested[0]
    prior = previous_topic(history)
    if len(requested) == 1 and tokens <= LANGUAGE_REQUEST | LANGUAGE[lang]:
        return repeat_answer(prior, history[-1][1] if prior else None, lang)
    if len(requested) == 1:
        # Keep the actual follow-up visible to emergency and topic rules.
        tokens = tokens - LANGUAGE[lang] - {"in", "mein", "में"}
    previous_lesson = LESSONS.get(prior)
    if previous_lesson:
        prior = previous_lesson["topic"]
    linked = bool(tokens & FOLLOW)
    # Explicit new information takes priority over an old topic or attached photo.
    python_bite = "python" in tokens and bool(
        tokens & {"bite", "bitten", "bites"} or ("bit" in tokens and tokens & {"me", "us", "her", "him", "child"}))
    snake_context = (bool(tokens & SNAKE) or python_bite
                     or (prior in ("reptile", "emergency") and not tokens & OTHER_ANIMAL))
    if tokens & {"snakebite", "snakebites", "सर्पदंश"} or (tokens & BITE and snake_context):
        return EMERGENCY[lang]
    if (tokens & {"bitten", "डसा", "डंसा", "डँसा", "दंश"} or (tokens & BITE and tokens & OTHER_ANIMAL)
            or ("bit" in tokens and tokens & {"me", "us", "him", "her", "child"})
            or (tokens & BITE and tokens & {"mujhe", "मुझे", "liya", "लिया"})):
        return BITE_HELP[lang]
    if (prior in {"emergency", "animal_bite"} and tokens and tokens <= (CONTINUATION | REQUEST)
            and tokens & (FOLLOW | REQUEST | {"now", "अब", "ab"})):
        return (EMERGENCY if prior == "emergency" else BITE_HELP)[lang]
    if tokens & REQUEST:
        return LIMIT[lang]
    if tokens & UNRELATED:
        return UNSUPPORTED[lang]
    topics = {key for key, terms in ALIASES.items() if terms & tokens}
    if "privacy" in topics or (tokens & DELETE and tokens & {"chat", "history", "चैट", "बातचीत"}):
        return TOPICS["privacy"][lang][int(bool(tokens & DELETE))]
    if "offline" in topics:
        return TOPICS["offline"][lang][int(bool(tokens & {"quota", "cloud", "क्लाउड"}))]
    domains = topics - {"photo"}
    if len(domains) > 1:
        return CLARIFY[lang]
    if context and tokens & RESULT and (not domains or domains == {context[0]}):
        return photo_summary(context[1], lang)
    if (previous_lesson and tokens & (FOLLOW | FOLLOW_DETAIL)
            and tokens <= (CONTINUATION | LINK_WORDS | FOLLOW_DETAIL) and len(tokens) <= 10):
        return previous_lesson[lang][1]
    answer = lesson_reply(tokens, domains, prior, lang)
    if answer:
        return answer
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
