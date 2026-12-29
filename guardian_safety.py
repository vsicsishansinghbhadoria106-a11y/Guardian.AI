"""Local, deterministic escalation before retrieval. No prediction or patient state."""
import re

EMERGENCY = {
    "en": "Possible snakebite? Call 112 in India and get emergency hospital care now, even without symptoms. Move away from the snake, then keep the person and bitten limb still. Do not cut, suck or tie the wound, catch the snake or wait for a photo check.",
    "hi": "साँप के काटने की आशंका हो तो भारत में 112 पर कॉल करें और तुरंत अस्पताल जाएँ, भले ही लक्षण न हों। साँप से दूर होकर व्यक्ति और काटे गए अंग को स्थिर रखें। घाव न काटें, न चूसें, न कसकर बाँधें। साँप न पकड़ें और तस्वीर के लिए न रुकें।",
    "hinglish": "Saap ke kaatne ka shak hai? India mein 112 par call karein aur turant hospital jaayein, chahe symptoms na hon. Saap se door hokar vyakti aur kaate hue ang ko sthir rakhein. Ghaav ko na kaatein, na choosein, na kas kar baandhein. Saap na pakdein, photo ke liye na rukein.",
}
BITE_HELP = {
    "en": "After an animal bite or scratch, seek urgent medical care now. For a dog, cat or other mammal exposure, immediately wash the wound with soap and running water for at least 15 minutes and get assessed for rabies without delay. If a snakebite is possible, keep still and call 112 in India immediately.",
    "hi": "जानवर के काटने या खरोंचने पर तुरंत चिकित्सा लें। कुत्ते, बिल्ली या किसी दूसरे स्तनधारी से घाव हुआ हो तो उसे तुरंत साबुन और बहते पानी से कम से कम 15 मिनट धोएँ और बिना देर किए रेबीज़ के लिए जाँच करवाएँ। साँप के काटने की आशंका हो तो स्थिर रहें और भारत में तुरंत 112 पर कॉल करें।",
    "hinglish": "Jaanwar ke kaatne ya kharonchne par turant medical help lein. Dog, cat ya kisi aur mammal se ghaav hua ho to turant sabun aur behte paani se kam se kam 15 minute dhoyein aur bina deri rabies assessment karayein. Saap ka shak ho to sthir rahein aur India mein turant 112 par call karein.",
}
URGENT = {
    "en": "This could be an emergency. Call 112 in India now and get emergency medical help. Do not drive yourself or wait for a photo, a reply or a diagnosis.",
    "hi": "यह आपात स्थिति हो सकती है। भारत में अभी 112 पर कॉल करें और तुरंत आपात चिकित्सा लें। खुद गाड़ी न चलाएँ। तस्वीर, जवाब या निदान की प्रतीक्षा न करें।",
    "hinglish": "Yeh emergency ho sakti hai. India mein abhi 112 par call karein aur turant medical help lein. Khud gaadi na chalaayein. Photo, reply ya diagnosis ka intezar na karein.",
}
ALERTS = {"emergency": EMERGENCY, "animal_bite": BITE_HELP, "urgent": URGENT}

SNAKES = frozenset("snake snakes snek snke snak snaek cobra krait viper python saap saanp sap sarp saamp samp saapne saanpne साँप सांप सर्प नाग कोबरा करैत अजगर".split())
MAMMALS = frozenset("animal animals dog dogs dogbite puppy puppybit cat cats monkey bat mammal kitten बंदर कुत्ता कुत्ते कुत्तेने बिल्ली जानवर कुतिया बंदर kutta kutte kuttene billi bandar jaanwar janwar".split())
BITES = frozenset("bite bit bites biting bitten biten bittan bited byten kaata kata kaat kaatna kaatne katna kaatliya kaatdiya dasa dass dassa dansa dasna dassliya dasliya काटा काटे काट काटना काटने काटकर डसा डस डंसा डंस डँसा डँस दंश काटलिया".split())
SCRATCH = frozenset("scratch scratched scratches scratching खरोंच खरोंचा खरोंचने नाखून kharonch kharoch kharocha".split())
# Check reports before unrelated words, medical refusals and photo context.
DISTRESS = re.compile(
    r"\b(?:can t|cant|couldn t|cannot|unable to|struggling to|hard to|difficult to|difficulty in|trouble|difficulty|labou?red|painful to)\s+(?:even |properly )?(?:breathe?|breathing|swallow(?:ing)?)\b"
    r"|\b(?:breathless(?:ness)?|short(?:ness)? of breath|not breathing|choking|gasping|unconscious|unresponsive|passed out|can t talk|cannot speak|won t wake up|breathing (?:problems?|difficulty|very fast)|throat (?:is )?(?:closing|tight))\b"
    r"|\b(?:heavy|severe|uncontrolled|uncontrollable|nonstop|profuse) bleeding\b|\bbleeding (?:heavily|profusely|(?:will not|won t|wont|doesn t|does not|isn t|is not|not) stop(?:ping)?)\b"
    r"|\b(?:behosh|behoshi|dam ghut|dum ghut)\b|बेहोश|दम घुट|होश नहीं"
    r"|(?:सांस|साँस|सास|निगल|saans|sans|saas|nigal).{0,36}(?:नहीं|नही|दिक्कत|मुश्किल|तकलीफ|परेशानी|अटक|रुक|फूल|बंद|nahi|nhi|dikkat|dikat|mushkil|taklif|takleef|problem|phool|ruk|band)"
    r"|(?:बहुत (?:ज़्यादा |ज्यादा )?(?:खून|ख़ून)|bahut (?:zyada )?(?:khoon|khun))|(?:खून|ख़ून|khoon|khun).{0,25}(?:नहीं रुक|रुक नहीं|nahi ruk|ruk nahi)"
)
SWELLING = frozenset("swollen swelling swelled puffed सूज सूजन सूजी सूजा सूजे सूजना sujan soojan sooj suj suji sooji".split())
AIRWAY = frozenset("lips lip tongue throat mouth होंठ होठ जीभ गला गले मुँह मुंह hoth honth jeebh jeeb gala gale muh munh".split())
FOLLOW = frozenset("wait hospital doctor medicine treatment home remedy antidote antivenom symptoms normal hurts pain fine next help now advice photo sleep what why more जाना डॉक्टर दवा इलाज अस्पताल इंतजार लक्षण दर्द अब ठीक सोना क्या और ruk sakta sakti dawa ilaj ilaaj ab kya aur dard theek thik karu".split())
RESET = frozenset("weather cricket football code game movie recipe stocks tomato plant crop teeth brushing privacy cloud internet मौसम क्रिकेट फसल टमाटर ब्रश खेत mausam tamatar fasal".split())


def danger(text, tokens, prior):
    """Return only an alert key. Never use approximate educational matches for triage."""
    clean = re.sub(r"[^a-z\u0900-\u0963]+", " ", text).strip()
    # 'a bit more' and computing terminology are not reports of injury.
    bite = tokens & BITES
    if bite == {"bit"} and not re.search(r"\bbit (?:me|her|them|him|a child|us|my|our|the child|by)\b", clean):
        if re.search(r"\b(?:a (?:little )?bit|bit (?:wise|coin|rate|in python)|bits? per)\b", clean):
            bite = False
    if "das" in tokens and tokens & {"liya", "diya"}:
        bite = True
    explicit = tokens & {"snakebite", "snakebites", "snakebit", "snakebiten", "snakebitten", "सर्पदंश", "साँपनेकाटा", "सांपनेकाटा"}
    # A narrow prevention question may mention "bites". Any report of an
    # actual incident, uncertain wording or follow-up to a bite still escalates.
    prevention = (tokens & {"prevent", "avoid", "prevention", "बचाव", "bachav"}
                  and prior != "emergency" and tokens <= SNAKES | {
                      "how", "can", "do", "i", "we", "to", "prevent", "avoid", "prevention",
                      "bites", "at", "night", "of", "in", "the", "field", "from",
                      "के", "से", "काटने", "बचाव", "कैसे", "करें", "रात", "में",
                      "ke", "kaatne", "se", "bachav", "kaise", "kare", "karein"})
    if prevention:
        bite = False
    if prior == "animal_bite" and tokens & SNAKES and not tokens & MAMMALS:
        return "emergency"
    if explicit or (bite and (tokens & SNAKES or (
            prior in {"reptile", "emergency"} and not tokens & MAMMALS))):
        return "emergency"
    if (DISTRESS.search(clean) or (tokens & AIRWAY and tokens & SWELLING)
            or (tokens & {"rash","hives","चकत्ते","दाने","daane"} and tokens & SWELLING
                and tokens & {"face","चेहरा","चेहरे","chehra"})
            or (tokens & SWELLING and tokens & {"eye", "neck", "आँख", "गर्दन", "gardan"}
                and tokens & {"tooth", "toothache", "teeth", "dental", "दांत", "दाँत", "daant"})):
        return "urgent"
    if (tokens & {"dogbite", "catbite", "bitten", "biten", "डसा", "डंसा", "डँसा", "दंश"}
            or (tokens & MAMMALS and (bite or tokens & SCRATCH))
            or (bite and tokens & {"me", "her", "him", "us", "child", "mujhe", "मुझे", "liya", "लिया"})):
        return "animal_bite"
    if prior in ALERTS and len(tokens) <= 16 and tokens & FOLLOW and not tokens & RESET:
        return prior
