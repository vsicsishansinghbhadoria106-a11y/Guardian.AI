"""Bounded multilingual retrieval. All state is supplied by the caller, with no network or disk history."""
import json
from pathlib import Path
import re
import unicodedata

from guardian_safety import ALERTS, BITE_HELP, EMERGENCY, URGENT, danger


def words(text):
    normalized = unicodedata.normalize("NFKC", text.casefold())
    return frozenset(re.findall(r"[a-z]+|[\u0900-\u0963]+", normalized))


BOOK = json.loads((Path(__file__).parent / "knowledge" / "answers.json").read_text(encoding="utf8"))
TOPICS = BOOK["topics"]
ROMAN = {k: words(t["roman"]) for k, t in TOPICS.items()}
ALIASES = {k: words(t["aliases"]) | ROMAN[k] for k, t in TOPICS.items()}
MIXED = words("hai hain ka ki ke kab kaise kyun kyu kya kare karu karun batao bataye aur mera meri "
              "mujhe mein nahi nahin hua hui gaya gayi ho aage ab kya lena loon dikhao samjhao "
              "saans nahi nhi dikkat saas sans khun khoon behosh khoon kharonch sooj sujan gala jeebh saamp kaata kata kaat dasa dass dassa dansa bina chalega chalta liya dawa dawai ilaj ilaaj") | frozenset().union(*ROMAN.values())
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
DELETE = words("clear delete erase remove hatao hatana mitao हटाओ हटाना मिटाएँ डिलीट")
UNSUPPORTED = {
    "hinglish": "Is sawaal ka bharosemand offline jawab mere paas nahi hai. Photo quality, daant, skin, fasal ya reptiles ke baare mein poochhein.",
    "en": "That’s outside my offline answers. I can help with photo checks, oral care, skin photos, crop observations or reptile safety.",
    "hi": "यह मेरी ऑफ़लाइन जानकारी के बाहर है। मैं तस्वीर की जाँच, दाँतों की देखभाल, त्वचा की तस्वीर, फसल या सरीसृपों से दूरी के बारे में बता सकता हूँ।",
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


# Concepts are local and explicit. Only resolve an unambiguous one-edit spelling
# of a longer educational term. Never infer a medical or safety verdict.
SPELLING = words("tomato tomatoes leaves yellowing yellow brown blight drooping affected brushing "
                 "toothpaste fluoride toothbrush dentist bleeding swollen ulcers toothache "
                 "dermatologist rashes itching sunscreen reptile lizard snakes privacy offline "
                 "resolution lighting photos picture camera contrast blurry tamatar pattiyan "
                 "khujli chhala twacha masoodon fasal roshni tasveer")
RESTRICTED = words("diagnose diagnosis medicine treatment prescription dosage pesticide antibiotic")
KNOWN = SPELLING | RESTRICTED | REQUEST | UNRELATED | CONTINUATION | MIXED | LINK_WORDS | RESULT
KNOWN |= frozenset().union(*ALIASES.values(), *(t for pair in CONCEPTS.values() for t in pair))


def deletions(word):
    return {word[:i]+word[i+1:] for i in range(len(word))}


def spelling_index():
    index = {}
    for term in SPELLING | RESTRICTED:
        for form in deletions(term) | {term}:
            index.setdefault(form, set()).add(term)
    return index


INDEX = spelling_index()


def adjacent(left, right):
    if len(left) != len(right):
        return left in deletions(right) or right in deletions(left)
    diff = [i for i, (a,b) in enumerate(zip(left,right)) if a != b]
    return len(diff) == 1 or (len(diff) == 2 and diff[1] == diff[0]+1
                              and left[diff[0]:diff[1]+1] == right[diff[0]:diff[1]+1][::-1])


def correct(term):
    if not (5 <= len(term) <= 16 and term.isascii()) or term in KNOWN:
        return term
    candidates = set().union(*(INDEX.get(k, ()) for k in deletions(term) | {term}))
    matches = [s for s in candidates if adjacent(term,s)]
    return matches[0] if len(matches) == 1 else term


SOURCES = words("source sources reference references evidence citation link links स्रोत संदर्भ प्रमाण saboot srot")
ASK_SOURCE = SOURCES | words("your the this that for of please me show give what is are where from "
                             "iska kya hai batao dikhao इसका क्या है बताओ बताइए दिखाएँ")
CROP_LIMIT = {
    "en": "I cannot recommend a spray, organic remedy or dose from these signs. Different problems can look alike. Take photos of both sides of the leaf and the whole plant. Ask a local crop specialist or India's Kisan Call Centre at 1800-180-1551 before applying anything.",
    "hi": "इन लक्षणों से मैं स्प्रे, जैविक उपाय या मात्रा नहीं सुझा सकता। अलग समस्याएँ एक जैसी दिख सकती हैं। पूरे पौधे और पत्ती के दोनों ओर की तस्वीरें लें। कुछ लगाने से पहले कृषि विशेषज्ञ या किसान कॉल सेंटर 1800-180-1551 से सलाह लें।",
    "hinglish": "In signs se main spray, organic upay ya dose nahi bata sakta. Alag problems ek jaisi dikh sakti hain. Poore paudhe aur patte ke dono taraf ki photos lein. Kuch lagaane se pehle krishi expert ya Kisan Call Centre 1800-180-1551 se salah lein.",
}
CROP_ACTION = words("organic remedy remedies treatment pesticide spray fungicide जैविक स्प्रे उपाय छिड़काव upay ilaaj ilaj")
HELP = {
    "en": "I can help with oral care, skin changes, crops, reptile safety and local photo checks. Try “Why are my tomato leaves yellow?” Then ask “more”, “source” or “in Hindi”. I cannot diagnose or prescribe.",
    "hi": "मैं दाँतों की देखभाल, त्वचा, फसल, सरीसृपों से दूरी और तस्वीर की जाँच में मदद कर सकता हूँ। पूछें “टमाटर के पत्ते पीले क्यों हैं?” फिर “और बताओ” या “स्रोत” पूछें। मैं निदान या दवा नहीं बता सकता।",
    "hinglish": "Main daant, skin, fasal, reptiles se doori aur photo checks par madad kar sakta hoon. Poochhein “Tamatar ke patte peele kyun hain?” Phir “aur batao” ya “source” poochhein. Main diagnosis ya dawa nahi bata sakta.",
}
GREET = words("hi hello hey namaste namaskar thanks thank नमस्ते नमस्कार धन्यवाद शुक्रिया shukriya help मदद madad")
INTRO = GREET | words("there what can you do who are guardian ai how use work topics please me with "
                      "kya tum aap ho kar sakte kaise meri karo आप कौन क्या कर सकते हैं कैसे मेरी करो")
ILLNESS = words("disease diseases infection infected healthy normal illness melanoma carcinoma condition बीमारी रोग स्वस्थ संक्रमण bimari")
VERDICT = words("which have has got my confirm tell name this that me detected am is kya kaun meri mera mujhe "
                "है कौन मेरी मेरा मुझे बताओ पुष्टि क्या")
FORBIDDEN = words("medication tablet tablets cream creams ointment antibiotics drug pills paracetamol steroid "
                  "remedies remedy vaccination injection vaccine prescribe recommend dose venomous harmless "
                  "danger dangerless poisonous edible antivenom ointments dawa dawai injection goli zeher "
                  "गोली टीका इंजेक्शन क्रीम मरहम जहरीला विषैला खतरनाक सुरक्षित दवाइयाँ दवाएं")
IRRELEVANT = words("car market cost costs price cheap expensive fruit vegetable calories nutrition recipe soup "
                   "cinema photoedit edit photoshop logo draw poem lyrics music wallpaper song games "
                   "bitcoin stock trading router email file database laptop power bank company coaching "
                   "match java javascript python coding exam examiners presentation essay speech whitening "
                   "jewellery leather wallet shoesize camera repair battery insurance celebrity shopping "
                   "yield profit soil fertilizer planting harvest season varieties variety spacing "
                   "yield irrigation watering balcony pruning pollination breed pet pets petting "
                   "बीमा बाजार कीमत भाव फल सब्जी मंडी खाद उर्वरक सिंचाई मौसम कहानी कविता नौकरी परीक्षा "
                   "bhav mandi daam keemat khaad sinchai recipe cricket mobile")
GENERAL = words("the a an is of and or this that in on for from into to with about at my i it these those are "
                "tell please care explain information tips help need me do you what why can show give would like "
                "how does work should take check checks local do takes pictures taking clear better clear "
                "blurry blur focus use get have see advice want know your learn more basics basic general "
                "guardian ai daily good proper health concern problem changes issue prevention hygiene education "
                "lighting light dark glare filters bright sunlight work offline connection data chat conversation "
                "history remove delete screen uploaded quick photo share shared pictures checking reports "
                "report results explain risk file files do saved without used does your upload send app using "
                "healthy hi hello questions advice please scanner available supported active enabled working "
                "क्या है हैं बारे बताओ बताइए जानकारी दो दीजिए कुछ मुझे सलाह की के का एक से में लिए करें कैसे "
                "और मेरी मेरा मेरे चाहिए करना स्पष्ट साफ अच्छी सही लें देखभाल समस्या पर बदलाव बताएं बताइये "
                "समझाओ बिना चलता काम यह चैट इसे हटाएँ मिटाएं याद जाता भेजते भेजी भेजना होती हैं रखता सेव "
                "दिखाओ मदद सामान्य रखूँ रखें धुंधली तस्वीरों फोटो क्यों"
                " baare bare kuch do par se liye mere mera meri mere kaise kya karein hai hain mujhe "
                "bataiye batao btao bata de karna rakhe rakhu dhyan lena lein lu loon wala wali chahiye "
                "saaf achhi achi sahi dekhbhal kare karu hoti hota ho sakta sakti tips karo samjhao dikhao")
MIXED |= words("mere iska btao kaise aap tum shukriya namaste namaskar karna kaise karen karein "
               "karna hai h madad hai kahan se baare lena lana loon lu chahiye gaye gya raha rahi rahe "
               "sakta sakti mujhe dikhao lein chahiye kabhi dard pehle niche aur hindi")
FOLLOW |= words("continue elaborate detail example examples steps next advice विस्तार बताएं बताइये समझाइए samjhao aage")
LINK_WORDS |= words("ones only first noticed started looks around started near both where they are there also "
                    "how much long often for time have need does use it after them gums "
                    "pehle wale wale hain rahe hue hua hai ka kya se pe par mein ye ke vo kab "
                    "पहले हैं वाली वाले पर में ही और हुए दिख रहे हुई हुआ वहाँ पास")
CONTINUATION |= FOLLOW | words("could you tell can give bit little continue details और भी आगे उदाहरण")

DETAIL = words("tips retake clearer again details next prepare दोबारा सुझाव dobara")
GENERAL |= words("fluoride cleaning सफाई वाला फ्लोराइड टूथपेस्ट विशेषज्ञ को doctor observations ko "
                 "jankari ke ki ka liye mein safai dekhbhal dhyan बता बताएं who "
                 "दिखा देखा काम करते स्कैनर kaam karta dikha bataun see saw expert")
MIXED |= words("karo kaun kisne hatao hatana mitao zehreeli zahreeli")
REQUEST |= words("पहचान जहरीली ज़हरीली विषैली zehreeli zahreeli")
IRRELEVANT |= words("password पासवर्ड राउटर spreadsheet फाइल फ़ाइल fruits फल उपज कमाई production productivity")
ALIASES["photo"] |= words("स्कैनर")
ALIASES["privacy"] |= words("निजी")
ALIASES["skin"] |= words("mole moles तिल til")
ALIASES["reptile"] |= words("viper krait करैत")
ALIASES["oral"] |= words("फ्लोराइड टूथपेस्ट")
ALIASES["crop"] |= words("पत्ता पत्तियों")


def lesson_reply(tokens, domains, prior, lang, previous_lesson=None):
    """Require a subject and intent, or a narrowly bounded continuation."""
    matches = set()
    for key, (action, subject) in CONCEPTS.items():
        topic = LESSONS[key]["topic"]
        if domains and topic not in domains:
            continue
        linked = (topic == prior and len(tokens) <= 14 and tokens <= action | LINK_WORDS)
        if tokens & action and (tokens & subject or linked):
            matches.add(key)
    if "rash_review" in matches:
        return LESSONS["rash_review"][lang][0]
    if "mole" in matches:
        matches.discard("change")
    if "spots" in matches:
        matches.discard("yellow")
    if "yellow" in matches:
        matches.discard("lower")
    if "home" in matches:
        matches.discard("avoid")
    if matches & {"gum_bleeding","ulcer","rinse","tooth_pain"}:
        matches.discard("duration")
    if "gum_bleeding" in matches or "ulcer" in matches:
        matches.discard("tooth_pain")
    if previous_lesson == "yellow" and tokens & CONCEPTS["spots"][0] and not domains - {"crop"}:
        matches.add("spots")
    if len(matches) > 1:
        return CLARIFY[lang]
    if matches:
        return LESSONS[matches.pop()][lang][0]


ENTRIES = {**TOPICS, **LESSONS}
FIXED = {**ALERTS, "help": HELP, "crop_limit": CROP_LIMIT, "limit": LIMIT, "clarify": CLARIFY}
REPLIES = {line:(key,i) for key,entry in ENTRIES.items() for lang in ("en","hi","hinglish")
           for i,line in enumerate(entry[lang])}
REPLIES.update({value:(key,0) for key,row in FIXED.items() for value in row.values()})
EMERGENCY_SOURCE = "https://keralapolice.gov.in/emergency-response-support-system"
SPECIAL_SOURCES = {
    "emergency": [TOPICS["reptile"]["source"], EMERGENCY_SOURCE],
    "animal_bite": ["https://rabiesfreeindia.mohfw.gov.in/faq",
                    "https://www.who.int/news-room/fact-sheets/detail/rabies"],
    "urgent": [EMERGENCY_SOURCE, "https://www.nhs.uk/conditions/anaphylaxis/",
               "https://www.sja.org.uk/first-aid-advice/severe-bleeding/"],
    "crop_limit": [LESSONS["kisan"]["source"]],
    "help": ["README.md"],
    "limit": ["README.md"],
}


def previous_topic(history):
    if history and history[-1][0] == "assistant":
        return REPLIES.get(history[-1][1], (None,0))[0]


def source_reply(prior, lang):
    entry = ENTRIES.get(prior)
    sources = [entry["source"], *entry.get("also", [])] if entry else SPECIAL_SOURCES.get(prior)
    if not sources:
        return UNSUPPORTED[lang]
    lead = {"hi":"संदर्भ", "hinglish":"Jaankari ka source", "en":"Reference"}
    return lead[lang] + " — " + " · ".join(sources)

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
    if prior in FIXED:
        return FIXED[prior][lang]
    if prior in ENTRIES:
        return ENTRIES[prior][lang][REPLIES[answer][1]]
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
    """Answer only from this session's last recognized reply and the packaged knowledge."""
    text = unicodedata.normalize("NFKC", user_text[:1200].casefold())
    tokens = words(text)
    lang = "hi" if re.search(r"[\u0900-\u097f]", text) else "en"
    if lang == "en" and tokens & MIXED:
        lang = "hinglish"
    requested = [name for name, terms in LANGUAGE.items() if tokens & terms]
    previous = previous_topic(history)
    prior = LESSONS.get(previous, {}).get("topic", previous)
    if previous == "crop_limit":
        prior = "crop"
    if len(requested) == 1:
        lang = requested[0]
        if tokens <= LANGUAGE_REQUEST | LANGUAGE[lang]:
            return repeat_answer(previous, history[-1][1] if previous else None, lang)
        tokens -= LANGUAGE[lang] | {"in", "mein", "में"}

    alert = danger(text, tokens, prior)
    if alert:
        return ALERTS[alert][lang]
    if (prior == "photo" and tokens & words("improve retake clearer better सुधारें saaf behtar")
            and tokens <= LINK_WORDS | GENERAL | words("improve clearer better सुधारें behtar")):
        return TOPICS["photo"][lang][1]
    if tokens & SOURCES and tokens <= ASK_SOURCE:
        return source_reply(previous, lang)
    if (tokens & GREET and tokens <= INTRO) or (
            tokens <= INTRO | {"kaun","sakte","ho","kar","तुम","कैसे","है"}
            and tokens & {"you","आप","aap","tum","तुम"}
            and tokens & {"who","what","कौन","क्या","kaun","kya"}):
        return HELP[lang]
    if "bit" in tokens:
        tokens -= {"bit", "little"}
    tokens = frozenset(map(correct, tokens))
    if len(requested) == 0 and lang == "en" and tokens & MIXED:
        lang = "hinglish"
    topics = {key for key, terms in ALIASES.items() if terms & tokens}
    domains = topics - {"photo", "offline", "privacy"}
    if (tokens & (REQUEST | FORBIDDEN | CROP_ACTION)
            or (tokens & ILLNESS and tokens & VERDICT)
            or (tokens & {"ok", "okay", "ठीक", "theek", "thik"} and tokens & VERDICT
                and tokens & (RESULT | words("rash skin mole wound साफ दाग त्वचा daag")))):
        if tokens & CROP_ACTION and (domains == {"crop"} or (
                prior == "crop" and not domains and tokens <= CROP_ACTION | GENERAL | REQUEST | LINK_WORDS |
                {"iska", "iske", "इसका", "इसके", "for", "any", "sprays"})):
            return CROP_LIMIT[lang]
        return LIMIT[lang]
    if tokens & ((UNRELATED | IRRELEVANT) - {"phone","camera","mobile"}):
        return UNSUPPORTED[lang]
    if tokens & {"show","send","generate","बनाओ","दिखाओ","dikhao"} and "photo" in topics and domains:
        return UNSUPPORTED[lang]
    if ("privacy" in topics and not tokens & (ALIASES["photo"] | words(
            "chat guardian privacy private data personal history conversation scans app images chats "
            "चैट निजी गोपनीयता जानकारी तस्वीरें gopniyata"))):
        return UNSUPPORTED[lang]
    if "privacy" in topics or (tokens & DELETE and tokens & {"chat", "history", "चैट", "बातचीत"}):
        return TOPICS["privacy"][lang][int(bool(tokens & DELETE))]
    if "offline" in topics:
        return TOPICS["offline"][lang][int(bool(tokens & {"quota", "cloud", "क्लाउड"}))]
    if len(domains) > 1:
        return CLARIFY[lang]
    if previous in LESSONS and tokens & (FOLLOW | FOLLOW_DETAIL) and len(tokens) <= 10 and (
            tokens <= CONTINUATION | LINK_WORDS | FOLLOW_DETAIL):
        return LESSONS[previous][lang][1]
    answer = lesson_reply(tokens, domains, prior, lang, previous)
    if answer:
        return answer
    if context and tokens & RESULT and (not domains or domains == {context[0]}) and (
            tokens <= GENERAL | RESULT | ALIASES["photo"] | ALIASES.get(context[0], set()) | MIXED):
        return photo_summary(context[1], lang)
    linked = bool(tokens & FOLLOW)
    if not domains and "photo" not in topics:
        if prior in TOPICS and tokens in (words("what should I do"), words("what now"),
                                        words("now what"), words("ab kya karu"), words("अब क्या करूँ")):
            return TOPICS[prior][lang][1]
        if linked and prior in TOPICS and tokens <= CONTINUATION and len(tokens) <= 10:
            return TOPICS[prior][lang][1]
        return UNSUPPORTED[lang]
    topic = next(iter(domains), "photo")
    # A lone word inside an otherwise unrelated question is insufficient.
    if tokens - (GENERAL | ALIASES[topic] | ALIASES["photo"] | FOLLOW | RESULT | {"phone", "mobile"}):
        return UNSUPPORTED[lang]
    detail = bool(tokens & DETAIL) or ("photo" in topics and topic in ("crop","skin"))
    if topic == "photo" and tokens & words("लेना लें lu lein loon"):
        detail = True
    if topic == "photo" and prior in {"skin","crop"} and linked:
        topic = prior
    return TOPICS[topic][lang][int(detail)]
