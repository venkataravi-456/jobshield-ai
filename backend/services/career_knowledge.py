"""Structured Indian career knowledge responses (English, Tamil, Hindi)."""

import re
from typing import Optional

from backend.utils.language_detector import LanguageCode


KNOWLEDGE_TOPICS = [
    {
        "id": "ctc_vs_inhand",
        "pattern": re.compile(r"(?:ctc.*in[- ]?hand|in[- ]?hand.*ctc|what\s+is\s+ctc|take[- ]?home\s+salary)", re.I),
        "en": (
            "**CTC vs. In-Hand Salary in India**\n\n"
            "- **CTC (Cost to Company):** Total annual amount the employer budgets for you. It usually includes Basic Pay, HRA, Special Allowances, employer PF contribution (12% of basic), gratuity, medical insurance, and variable/performance bonus.\n"
            "- **In-Hand (Take-Home) Salary:** Actual cash credited to your bank account each month after subtracting employee PF, income tax (TDS), professional tax, and excluding non-cash or annual/variable components.\n\n"
            "**Tip:** Always ask HR for a monthly salary breakup sheet before accepting an offer."
        ),
        "ta": (
            "**CTC மற்றும் கையில் கிடைக்கும் சம்பளம் (In-Hand Salary) வித்தியாசம்**\n\n"
            "- **CTC (Cost to Company):** ஒரு வருடத்திற்கு நிறுவனம் உங்களுக்காக செலவிடும் மொத்தத் தொகை (Basic, HRA, அலவன்ஸ்கள், நிறுவனத்தின் PF பங்களிப்பு, gratuity, காப்பீடு, variable bonus).\n"
            "- **In-Hand Salary:** பணியாளர் PF, வருமான வரி (TDS), தொழில் வரி ஆகியவை கழிக்கப்பட்ட பிறகு மாதம் உங்கள் வங்கிக் கணக்கில் வரும் தொகை.\n\n"
            "**ஆலோசனை:** ஆஃபர் கடிதத்தை ஏற்கும் முன் மாத சம்பளப் பிரிப்பை (salary breakup) HR-இடம் கேளுங்கள்."
        ),
        "hi": (
            "**भारत में CTC और इन-हैंड (Take-Home) सैलरी में अंतर**\n\n"
            "- **CTC (Cost to Company):** कंपनी द्वारा आप पर किया जाने वाला कुल वार्षिक खर्च। इसमें Basic, HRA, अलाउंस, नियोक्ता PF योगदान, ग्रेच्युटी, बीमा और वेरिएबल बोनस शामिल हो सकते हैं।\n"
            "- **In-Hand Salary:** कर्मचारी PF, इनकम टैक्स (TDS), प्रोफेशनल टैक्स कटने और वार्षिक/वेरिएबल हिस्से को हटाने के बाद हर महीने बैंक खाते में आने वाली राशि।\n\n"
            "**सलाह:** ऑफर स्वीकार करने से पहले HR से मासिक सैलरी ब्रेकअप जरूर मांगें।"
        ),
    },
    {
        "id": "offer_checklist",
        "pattern": re.compile(r"(?:documents?\s+(?:should\s+i\s+check|to\s+verify)|offer\s+letter\s+checklist|before\s+accepting\s+(?:a|an)?\s*job\s+offer)", re.I),
        "en": (
            "**Offer Letter Verification Checklist**\n\n"
            "1. **Company identity:** Legal name, CIN/GST registration (check on MCA portal), and physical office address.\n"
            "2. **Sender domain:** Confirm the offer came from the exact official corporate domain.\n"
            "3. **Compensation breakup:** Fixed vs. variable pay, bonus conditions, PF, and deductions.\n"
            "4. **Joining terms:** Role title, reporting location, joining date, probation duration, and notice period.\n"
            "5. **Fee/bond clauses:** Watch for any upfront payment, training fee, or ambiguous service bond penalty.\n"
            "6. **Document safety:** Never share OTPs or original certificates before independent verification."
        ),
        "ta": (
            "**ஆஃபர் லெட்டர் சரிபார்ப்புப் பட்டியல்**\n\n"
            "1. நிறுவனத்தின் முழுப் பெயர், முகவரி மற்றும் பதிவு விவரம்.\n"
            "2. அனுப்பிய மின்னஞ்சல் அதிகாரப்பூர்வ company domain தானா என்பதைச் சரிபார்க்கவும்.\n"
            "3. Fixed மற்றும் variable சம்பளப் பிரிப்பு, PF மற்றும் பிடித்தங்கள்.\n"
            "4. பதவி, இடம், joining date, probation காலம், notice period.\n"
            "5. முன்கூட்டிய கட்டணம் அல்லது தெளிவற்ற service bond விதிகள் உள்ளதா எனப் பார்க்கவும்.\n"
            "6. சரிபார்ப்பதற்கு முன் OTP அல்லது அசல் சான்றிதழ்களை வழங்க வேண்டாம்."
        ),
        "hi": (
            "**ऑफर लेटर जांचने की चेकलिस्ट**\n\n"
            "1. कंपनी का कानूनी नाम, कार्यालय का पता और रजिस्ट्रेशन विवरण (MCA पोर्टल पर जांचें)।\n"
            "2. ईमेल कंपनी के आधिकारिक कॉर्पोरेट डोमेन से आया है या नहीं।\n"
            "3. सैलरी ब्रेकअप: फिक्स्ड बनाम वेरिएबल पे, PF और कटौतियाँ।\n"
            "4. पद, स्थान, जॉइनिंग डेट, प्रोबेशन अवधि और नोटिस पीरियड।\n"
            "5. कोई अग्रिम भुगतान, ट्रेनिंग फीस या अस्पष्ट सर्विस बॉन्ड क्लॉज तो नहीं है।\n"
            "6. स्वतंत्र पुष्टि से पहले OTP या मूल दस्तावेज़ साझा न करें।"
        ),
    },
    {
        "id": "verify_recruiter",
        "pattern": re.compile(r"(?:verify\s+(?:whether\s+)?(?:a\s+)?recruiter|check\s+if\s+(?:a\s+)?recruiter\s+is\s+real|is\s+this\s+recruiter\s+(?:real|genuine|legit))", re.I),
        "en": (
            "**How to Independently Verify a Recruiter**\n\n"
            "1. **Check the email domain** carefully for typos or look-alike domains (e.g., `infosys-careers.com` vs. the official corporate domain).\n"
            "2. **Look up the Job ID** directly on the company's official careers page (type the URL yourself rather than clicking unknown links).\n"
            "3. **Cross-check LinkedIn** for the recruiter's employment history, mutual connections, and activity.\n"
            "4. **Call the company's publicly listed corporate HR number** to confirm the requisition.\n"
            "5. **Check if they ask for money or OTPs:** Treat any upfront fee demand as a major warning sign."
        ),
        "ta": (
            "**ஒரு Recruiter உண்மையிலேயே நிறுவனத்தில் பணிபுரிகிறாரா என்பதைச் சரிபார்க்கும் வழிகள்**\n\n"
            "1. மின்னஞ்சல் domain-இல் எழுத்துப் பிழைகள் அல்லது போலி domain உள்ளதா எனப் பார்க்கவும்.\n"
            "2. நிறுவனத்தின் அதிகாரப்பூர்வ careers பக்கத்தை நீங்களே திறந்து Job ID உள்ளதா எனச் சரிபார்க்கவும்.\n"
            "3. LinkedIn-இல் recruiter-இன் பணி வரலாற்றைப் பரிசோதிக்கவும்.\n"
            "4. நிறுவனத்தின் பொதுவில் உள்ள அதிகாரப்பூர்வ HR எண்ணைத் தொடர்புகொண்டு உறுதிப்படுத்தவும்.\n"
            "5. பணம் அல்லது OTP கேட்டால் உடனே நிறுத்தவும்."
        ),
        "hi": (
            "**रिक्रूटर को स्वतंत्र रूप से कैसे सत्यापित करें**\n\n"
            "1. ईमेल डोमेन की स्पेलिंग ध्यान से जांचें (मिलते-जुलते फर्जी डोमेन से सावधान रहें)।\n"
            "2. खुद से कंपनी का आधिकारिक करियर पेज खोलकर जॉब आईडी मिलाएं।\n"
            "3. LinkedIn पर रिक्रूटर का कार्य अनुभव और प्रोफाइल गतिविधि देखें।\n"
            "4. कंपनी के सार्वजनिक रूप से सूचीबद्ध आधिकारिक HR नंबर पर कॉल करके पुष्टि करें।\n"
            "5. यदि कोई अग्रिम फीस या OTP मांगे तो तुरंत सतर्क हो जाएं।"
        ),
    },
    {
        "id": "bond_notice",
        "pattern": re.compile(r"(?:service\s*bond|employment\s*bond|notice\s*period|probation\s*period)", re.I),
        "en": (
            "**Notice Period, Probation & Service Bonds in India**\n\n"
            "- **Probation Period:** Trial phase (commonly 3–6 months) where notice periods may be shorter while performance is evaluated.\n"
            "- **Notice Period:** Time you must serve after resigning (commonly 30–90 days in Indian IT/corporate roles).\n"
            "- **Service Bond / Training Agreement:** Some employers ask for a commitment period tied to documented training costs. Read the exact duration, exit buyout terms, and ensure no upfront cash deposit is demanded before joining."
        ),
        "ta": (
            "**Notice Period, Probation மற்றும் Service Bond விளக்கம்**\n\n"
            "- **Probation:** ஆரம்ப மதிப்பீட்டு காலம் (பொதுவாக 3–6 மாதங்கள்).\n"
            "- **Notice Period:** ராஜினாமா செய்த பிறகு பணியாற்ற வேண்டிய காலம் (30–90 நாட்கள்).\n"
            "- **Service Bond:** பயிற்சிச் செலவிற்கு ஈடாக சில நிறுவனங்கள் ஒப்பந்தம் கேட்கலாம். முன்பணம் செலுத்தச் சொல்வதை எச்சரிக்கையுடன் தவிர்க்கவும்."
        ),
        "hi": (
            "**नोटिस पीरियड, प्रोबेशन और सर्विस बॉन्ड**\n\n"
            "- **प्रोबेशन अवधि:** शुरुआती मूल्यांकन समय (आमतौर पर 3–6 महीने)।\n"
            "- **नोटिस पीरियड:** इस्तीफे के बाद काम करने की अवधि (भारत में अक्सर 30–90 दिन)।\n"
            "- **सर्विस बॉन्ड:** कुछ कंपनियाँ प्रशिक्षण लागत के लिए निश्चित अवधि की शर्त रखती हैं। जॉइनिंग से पहले नकद जमा न करें और शर्तें ध्यान से पढ़ें।"
        ),
    },
]


def lookup_career_answer(text: str, lang: LanguageCode) -> Optional[str]:
    """Return a concise career guidance answer if the query matches a known topic."""
    for topic in KNOWLEDGE_TOPICS:
        if topic["pattern"].search(text):
            return topic.get(lang, topic["en"])
    return None
