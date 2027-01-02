"""Follow-ups quote the saved assessment. No model calls and no new prescriptions."""
from guardian_assistant import words, danger, MIXED
from .advice import SOURCES, NEXT, REFERRAL, SOIL


def reply(prompt, report):
    tokens = words(prompt)
    if danger(prompt.casefold(),tokens,"crop") or tokens & words(
            "bite bitten snake snakebite skin mouth tooth teeth person child face rash सांप दांत त्वचा काटा"):
        return None
    hindi = any("\u0900" <= c <= "\u097f" for c in prompt)
    mixed = bool(tokens & (MIXED | words("kyu kya karu bimari dawa khad khaad")))
    def local(en, hi, roman):
        return hi if hindi else roman if mixed else en
    summary = (f"{report.name}. {report.health}. {', '.join(report.signs)}. "
               f"{report.condition}. Urgency: {report.risk}").replace(". .", ".")
    if report.scope and tokens & words("specialist coverage scope पहचान"):
        return report.scope
    if tokens & words("privacy upload private shared गोपनीयता निजी"):
        return local("Crop chat uses report text only. Opting in sends photos to Google. Free inputs may be reviewed.",
                     "चैट केवल रिपोर्ट पढ़ती है। सहमति देने पर फोटो Google को भेजी जाती हैं।",
                     "Chat sirf report padhti hai. Opt in karne par photos Google ko jaati hain.")
    if tokens & words("fertiliser fertilizer nutrient khad khaad khaad खाद उर्वरक nutrients"):
        return local(SOIL, "सिर्फ फोटो के आधार पर खाद न डालें। पहले मिट्टी की जाँच और मृदा स्वास्थ्य कार्ड देखें।",
                     "Sirf photo dekh kar khaad na daalein. Pehle soil test aur Soil Health Card dekhein.")
    if report.requests and tokens & words("views photos photo picture angle missing तस्वीर फोटो tasveer"):
        return report.requests
    if report.reasoning and tokens & words("why reason evidence alternatives alternative kyu kyun क्यों सबूत"):
        return report.reasoning+" "+report.requests
    if tokens & words("source sources evidence links reference references proof स्रोत जानकारी"):
        return "\n".join(SOURCES[k].publisher+" - "+SOURCES[k].url for k in report.sources)
    if tokens & words("spread spreading contagious fail phail phel failti phailti फैल फैलती फैलेगी"):
        return local("Spread cannot be confirmed from these views. Compare nearby plants and dates.",
                     "इन तस्वीरों से फैलाव तय नहीं होता। पास के पौधों और पुरानी तस्वीरों से तुलना करें।",
                     "Photo se phailna confirm nahi hota. Paas ke paudhon aur purani photos se compare karein.")+" "+report.differential
    if tokens & words("doctor expert kvk consult help madad kab सलाह विशेषज्ञ संपर्क कब"):
        return local(REFERRAL, "नुकसान बढ़े या कारण साफ न हो तो फोटो के साथ जिला कृषि विज्ञान केंद्र से संपर्क करें।",
                     "Nuksan badhe ya wajah clear na ho to photos ke saath district KVK se baat karein.")
    if tokens & words("prevent prevention avoid bachav bachao bachaye रोकथाम बचाव"):
        return local("", "नई पत्तियों और पास के पौधों पर नज़र रखें। ", "Nayi pattiyan aur paas ke paudhe check karein. ")+report.prevention
    if tokens & words("spray medicine chemicals chemical pesticide dose management treatment treat manage karu kare abhi turant immediately action next dawa इलाज दवा करूँ करें अभी"):
        return local("Do not choose a product or dose from a photo. ",
                     "फोटो देखकर दवा या मात्रा तय न करें। ",
                     "Photo se dawa ya dose decide na karein. ")+report.action+" "+NEXT
    if tokens & words("report result results risk urgent severity disease diagnosis plant crop symptoms problem healthy condition bimari rog fasal paudha kya खतरा रोग बीमारी फसल रिपोर्ट"):
        return local("From this report only. ", "यह केवल तस्वीर का अनुमान है। ",
                     "Yeh sirf photo ka andaza hai. ")+summary+". "+report.reason+". "+report.differential+(" "+report.reasoning if report.reasoning else "")
    return None
