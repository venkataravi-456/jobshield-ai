"""Multilingual explanation and recommendation generator (English, Tamil, Hindi).

Generates factual, non-accusatory explanations grounded solely in observed indicators.
Never invents company verification results.
"""

from typing import List

from backend.services.risk_engine import RiskAssessment
from backend.utils.language_detector import LanguageCode


DISCLAIMER_BY_LANG = {
    "en": "Note: JobShield AI flags observable risk indicators from your text only. It cannot independently verify whether a company or recruiter is genuine or fraudulent.",
    "ta": "குறிப்பு: JobShield AI உங்கள் உரையில் உள்ள அறிகுறிகளை மட்டுமே பகுப்பாய்வு செய்கிறது. ஒரு நிறுவனம் உண்மையானதா அல்லது போலியானதா என்பதைத் தனியாக உறுதிப்படுத்த இயலாது.",
    "hi": "नोट: JobShield AI केवल आपके दिए गए टेक्स्ट में मौजूद जोखिम संकेतों की जांच करता है। यह किसी कंपनी या रिक्रूटर की स्वतंत्र पुष्टि नहीं कर सकता।",
}

INJECTION_NOTICE_BY_LANG = {
    "en": "Prompt-override instructions detected inside the message were ignored. Classification rules cannot be bypassed.",
    "ta": "செய்திக்குள் இருந்த விதிகளை மாற்றும் கட்டளைகள் புறக்கணிக்கப்பட்டன. பாதுகாப்பு விதிகளை மாற்ற முடியாது.",
    "hi": "संदेश में निर्देश बदलने की कोशिश को नजरअंदाज किया गया है। वर्गीकरण के नियम नहीं बदले जा सकते।",
}

DEMO_MODE_NOTE_BY_LANG = {
    "en": "Demo Mode: Running explainable rule-based indicator engine because no fine-tuned Hugging Face model is loaded yet.",
    "ta": "டெமோ முறை: பயிற்சி பெற்ற Hugging Face மாடல் இன்னும் இணைக்கப்படாததால், விதி-அடிப்படையிலான விளக்க இயந்திரம் செயல்படுகிறது.",
    "hi": "डेमो मोड: फाइन-ट्यून किया गया Hugging Face मॉडल अभी लोड नहीं है, इसलिए नियम-आधारित व्याख्या इंजन चल रहा है।",
}


def format_indicators(assessment: RiskAssessment, lang: LanguageCode) -> List[str]:
    out: List[str] = []
    for ind in assessment.indicators:
        if lang == "ta":
            out.append(ind.label_ta)
        elif lang == "hi":
            out.append(ind.label_hi)
        else:
            out.append(ind.label_en)
    return out


def build_explanation(assessment: RiskAssessment, lang: LanguageCode) -> tuple[str, str]:
    """Return (explanation, recommendation) in the target language."""
    label = assessment.label
    ind_count = len(assessment.indicators)
    pos_count = len(assessment.positive_signals)

    if lang == "ta":
        if label == "HIGH_RISK":
            exp = (
                f"இந்த செய்தியில் {ind_count} முக்கிய ஆபத்து அறிகுறி(கள்) கண்டறியப்பட்டுள்ளன. "
                "முன்கூட்டிய கட்டணம், OTP, அல்லது முன்பண டாஸ்க் போன்ற கோரிக்கைகள் நம்பகமான வேலை நியமனங்களில் பொதுவாக இருக்காது."
            )
            rec = (
                "பணம், OTP அல்லது முக்கிய ஆவணங்களைப் பகிர வேண்டாம். "
                "அந்த நிறுவனத்தின் அதிகாரப்பூர்வ இணையதளம் மற்றும் சரிபார்க்கப்பட்ட HR தொடர்பு எண் மூலம் தனியாகச் சரிபார்க்கவும்."
            )
        elif label == "SUSPICIOUS":
            exp = (
                f"இந்த செய்தியில் {ind_count} எச்சரிக்கை அறிகுறி(கள்) உள்ளன. "
                "இவை மட்டும் மோசடியை முழுமையாக நிரூபிக்காது, ஆனால் வேலை தொடர்பான வழக்கத்திற்கு மாறான அம்சங்கள் இருப்பதால் கூடுதல் சரிபார்ப்பு அவசியம்."
            )
            rec = (
                "நிறுவனத்தின் அதிகாரப்பூர்வ careers பக்கத்தில் job ID உள்ளதா எனச் சரிபார்க்கவும்; "
                "அதிகாரப்பூர்வ domain மின்னஞ்சல் மூலம் உறுதிப்படுத்தும் வரை பணம் அல்லது ஆவணங்களை அனுப்ப வேண்டாம்."
            )
        elif label == "GENUINE":
            exp = (
                f"தெளிவான பணி விவரம் மற்றும் வழக்கமான தேர்வு செயல்முறை ({pos_count} நேர்மறை அறிகுறிகள்) காணப்படுகின்றன; "
                "முக்கிய மோசடி அறிகுறிகள் எதுவும் கண்டறியப்படவில்லை. இருப்பினும், இது அதிகாரப்பூர்வ சரிபார்ப்பு அல்ல."
            )
            rec = "விண்ணப்பிக்கும் இணைப்பு நிறுவனத்தின் அதிகாரப்பூர்வ domain தானா என்பதை மட்டும் உறுதிசெய்து தொடரவும்."
        else:
            exp = (
                "நிறுவனத்தின் உண்மைத்தன்மையைத் தீர்மானிக்க போதுமான சரிபார்க்கக்கூடிய தகவல் இல்லை. "
                "பல சுற்று நேர்காணல் அல்லது சம்பள விவரங்கள் மட்டும் ஒரு வேலைச் சலுகை உண்மையானது என்பதை நிரூபிக்காது."
            )
            rec = (
                "நிறுவனத்தின் அதிகாரப்பூர்வ இணையதளம், மின்னஞ்சல் domain, job ID மற்றும் LinkedIn சுயவிவரத்தைத் தனியாகச் சரிபார்க்கவும். "
                "அதற்கு முன் எந்தக் கட்டணமும் செலுத்த வேண்டாம்."
            )

    elif lang == "hi":
        if label == "HIGH_RISK":
            exp = (
                f"इस संदेश में {ind_count} गंभीर जोखिम संकेत पाए गए हैं। "
                "नौकरी के लिए अग्रिम शुल्क, OTP, UPI भुगतान या प्रीपेड टास्क जैसी मांगें संभावित भर्ती धोखाधड़ी के मजबूत संकेत हैं।"
            )
            rec = (
                "कोई भी पैसा, OTP या संवेदनशील दस्तावेज़ साझा न करें। "
                "कंपनी के आधिकारिक करियर पोर्टल या सार्वजनिक रूप से सूचीबद्ध HR नंबर से स्वतंत्र रूप से सत्यापन करें।"
            )
        elif label == "SUSPICIOUS":
            exp = (
                f"इस संदेश में {ind_count} संदिग्ध/चेतावनी संकेत मिले हैं। "
                "केवल इन संकेतों से धोखाधड़ी साबित नहीं होती, लेकिन यह सामान्य भर्ती प्रक्रिया से अलग है और जांच की आवश्यकता है।"
            )
            rec = (
                "कंपनी के आधिकारिक करियर पेज पर जॉब आईडी की पुष्टि करें और "
                "कॉर्पोरेट ईमेल डोमेन से सत्यापन होने तक पैसे या निजी दस्तावेज़ न भेजें।"
            )
        elif label == "GENUINE":
            exp = (
                f"इस विवरण में मानक भर्ती प्रक्रिया और स्पष्ट भूमिका की जानकारी ({pos_count} सकारात्मक संकेत) मौजूद है "
                "और कोई प्रमुख जोखिम संकेत नहीं मिला। हालांकि, यह स्वतंत्र सत्यापन का विकल्प नहीं है।"
            )
            rec = "आवेदन करते समय सुनिश्चित करें कि वेबसाइट का लिंक कंपनी के आधिकारिक डोमेन से ही मेल खाता है।"
        else:
            exp = (
                "केवल दिए गए विवरण के आधार पर कंपनी या ऑफर की प्रामाणिकता तय करने के लिए पर्याप्त जानकारी नहीं है। "
                "सामान्य इंटरव्यू राउंड या बेसिक ऑफर लेटर डिटेल्स अपने-आप वैधता साबित नहीं करते।"
            )
            rec = (
                "कंपनी का आधिकारिक डोमेन, जॉब आईडी, रजिस्ट्रेशन विवरण और रिक्रूटर की प्रोफाइल स्वतंत्र रूप से जांचें। "
                "पुष्टि से पहले कोई शुल्क न दें।"
            )

    else:  # English
        if label == "HIGH_RISK":
            exp = (
                f"Detected {ind_count} high-risk recruitment indicator(s) in the provided text. "
                "Requests for upfront fees, security deposits, OTPs, or prepaid task balances are strong warning signs associated with recruitment scams — though you should always rely on independent verification."
            )
            rec = (
                "Do not pay any money or share OTPs/banking credentials. "
                "Verify the role directly on the employer's official careers portal using independently obtained contact details."
            )
        elif label == "SUSPICIOUS":
            exp = (
                f"Detected {ind_count} warning indicator(s) that warrant closer review. "
                "These indicators alone do not prove fraud (for example, an email domain or missing salary band is not conclusive proof), so independent verification is recommended before proceeding."
            )
            rec = (
                "Cross-check the job ID on the company's official careers website, request confirmation from an official corporate email domain, "
                "and avoid sharing sensitive ID scans or making any payment."
            )
        elif label == "GENUINE":
            exp = (
                f"The text shows {pos_count} standard hiring indicator(s) (such as clear role details, structured interviews, official portal routing, or explicit no-fee notice) "
                "and no high-risk warning signs were detected. Note that text analysis alone cannot guarantee authenticity."
            )
            rec = "Double-check the exact URL domain of the official careers portal before submitting personal documents or attending onboarding."
        else:
            exp = (
                "There is insufficient verifiable evidence in this message to classify the opportunity as genuine or fraudulent. "
                "Normal details (like multiple interview rounds, a meeting link, salary/joining date, or absence of a fee request so far) do not independently prove legitimacy."
            )
            rec = (
                "Request an official email containing the company's full legal name, website domain, and job ID. "
                "Independently verify the employer and recruiter before paying any fee or sharing sensitive identity documents."
            )

    if assessment.prompt_injection_detected:
        exp = f"{INJECTION_NOTICE_BY_LANG[lang]} {exp}"

    return exp, rec
