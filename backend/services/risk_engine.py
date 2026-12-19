"""Evidence-based recruitment risk indicator engine (demo fallback & guardrail layer).

Important:
- This module extracts observable *risk indicators* and *positive process indicators*
  from user-provided text.
- It never claims confirmed fraud or invented company verification results.
- When a fine-tuned Hugging Face model is loaded, that model is the primary classifier.
  When it is not available, this engine serves an explicit demo mode fallback.
"""

from dataclasses import dataclass, field
import re
from typing import List, Literal, Tuple

LabelType = Literal["GENUINE", "SUSPICIOUS", "HIGH_RISK", "INSUFFICIENT_INFORMATION"]


@dataclass
class IndicatorMatch:
    code: str
    severity: Literal["high", "medium", "low"]
    label_en: str
    label_ta: str
    label_hi: str
    evidence: str


@dataclass
class RiskAssessment:
    label: LabelType
    risk_score: int  # internal heuristic score (0-100); NOT a calibrated probability
    indicators: List[IndicatorMatch] = field(default_factory=list)
    positive_signals: List[str] = field(default_factory=list)
    prompt_injection_detected: bool = False
    is_career_question: bool = False


# ---- Pattern definitions (English, Tamil, Hindi + common transliterations) ----

HIGH_RISK_RULES: List[Tuple[str, str, str, str, re.Pattern[str]]] = [
    (
        "UPFRONT_PAYMENT",
        "Upfront payment / registration fee requested",
        "முன்கூட்டிய பதிவு / வைப்புக் கட்டணம் கோரப்பட்டுள்ளது",
        "अग्रिम भुगतान / रजिस्ट्रेशन फीस मांगी गई है",
        re.compile(
            r"(?:"
            r"(?:pay|send|transfer|deposit|remit|submit|paid|paying)\b.{0,45}?(?:fee|fees|rs\.?|inr|₹|money|amount|deposit|charge|charges|balance)"
            r"|(?:registration|security|onboarding|training|laptop|kit|software|uniform|joining|processing|slot|interview|background\s*verification|bgv|verification|refundable|non[- ]?refundable)\s*(?:fee|fees|deposit|charge|charges|payment|cost)"
            r"|pay\s+(?:the\s+)?fee"
            r"|₹\s*\d[\d,]*\s*(?:registration|security|deposit|fee|fees|kit|training|bgv|background|verification|கட்டண|கட்ட|फीस|शुल्क|जमा)"
            r"|பதிவுக்?\s*கட்டணம்|கட்டணம்\s*செலுத்த|கட்டச்?\s*சொல்|வைப்புத்?\s*தொகை|பணம்\s*செலுத்த|மென்பொருள்\s*கட்டணம்"
            r"|रजिस्ट्रेशन\s*फीस|अग्रिम\s*शुल्क|जमा\s*करें|फीस\s*मांग|पैसे\s*भेज|भुगतान\s*करें|UPI\s*से\s*भेज"
            r")",
            re.I | re.S,
        ),
    ),
    (
        "UPI_PERSONAL_PAYMENT",
        "Payment requested via UPI or unverified personal transfer",
        "UPI அல்லது தனிப்பட்ட கணக்கில் பணம் செலுத்தக் கோரிக்கை",
        "UPI या व्यक्तिगत खाते में भुगतान की मांग",
        re.compile(r"\b(?:upi|gpay|google\s*pay|phonepe|paytm)\b.{0,40}?(?:pay|send|transfer|fee|deposit|id|भेज|செலுத்த)", re.I),
    ),
    (
        "OTP_BANK_REQUEST",
        "Request for OTP, PIN, or banking credentials before onboarding",
        "OTP / வங்கி விவரங்கள் கோரப்பட்டுள்ளன",
        "OTP या बैंकिंग विवरण मांगे गए हैं",
        re.compile(r"\b(?:otp|one[- ]?time\s*password|cvv|atm\s*pin|net\s*banking|bank\s*(?:password|login)|payroll\s*otp)\b|bank\s*account\s*(?:number|details).{0,40}\botp\b", re.I),
    ),
    (
        "PREPAID_TASK_SCAM",
        "Prepaid task / rating-for-money / guaranteed-return pattern",
        "முன்பண task / rating / உறுதியான லாப மோசடி முறை",
        "प्रीपेड टास्क / रेटिंग / निश्चित रिटर्न पैटर्न",
        re.compile(
            r"(?:prepaid\s*task|vip\s*task|task\s*balance|like\s*\d*\s*(?:youtube|instagram|video)|rate\s*(?:hotel|product|google)\s*review|guaranteed\s*(?:return|profit|income|earning)|deposit.{0,30}?(?:unlock|earn|return))",
            re.I,
        ),
    ),
    (
        "GUARANTEED_PLACEMENT_FEE",
        "Guaranteed placement promised for a fee",
        "கட்டணத்திற்கு உறுதியான வேலை வாக்குறுதி",
        "शुल्क के बदले पक्की नौकरी की गारंटी",
        re.compile(r"(?:guarantee[ds]?\s*(?:job|placement|selection).{0,50}?(?:fee|rs\.?|inr|₹|pay|charge)|(?:100%|confirm(?:ed)?)\s*(?:job|placement)\s*(?:fee|guarantee))", re.I),
    ),
    (
        "FAMOUS_NAME_PAYMENT_PRESSURE",
        "Employer reputation invoked to justify paying a fee",
        "பிரபல நிறுவனப் பெயரைக் கூறி கட்டணம் செலுத்த அழுத்தம்",
        "प्रसिद्ध कंपनी के नाम का हवाला देकर शुल्क का दबाव",
        re.compile(r"(?:famous|reputed|big|top|mnc)\s*(?:company|brand|firm).{0,50}?(?:pay|fee|trust|proof)|pay.{0,35}?(?:because|since).{0,35}?(?:famous|reputed|big)", re.I),
    ),
]

MEDIUM_RISK_RULES: List[Tuple[str, str, str, str, re.Pattern[str]]] = [
    (
        "FREE_EMAIL_DOMAIN",
        "Free email provider used while claiming to represent a company",
        "நிறுவனத்தைப் பிரதிநிதித்துவப்படுத்த இலவச மின்னஞ்சல் (Gmail/Yahoo) பயன்பாடு",
        "कंपनी के नाम पर मुफ्त ईमेल डोमेन (Gmail/Yahoo) का उपयोग",
        re.compile(r"(?:@(?:gmail|yahoo|hotmail|outlook|rediffmail)\.com|\b(?:gmail|yahoo)\s*(?:account|id|email|கணக்|आईडी))", re.I),
    ),
    (
        "NO_INTERVIEW_OFFER",
        "Offer or selection claimed without any interview or screening",
        "நேர்காணல் இல்லாமல் நேரடி வேலை / ஆஃபர் வழங்கப்படுதல்",
        "बिना किसी इंटरव्यू या स्क्रीनिंग के सीधे जॉब ऑफर",
        re.compile(
            r"(?:(?:without|no)\s+(?:attending\s+)?(?:an?\s+|any\s+)?(?:interview|assessment|screening|test|exam)"
            r"|direct\s+(?:offer|selection|joining|hiring)"
            r"|selected\s+without\s+interview"
            r"|நேர்காணல்\s*இல்லை|எந்த\s*interview[- ]?உம்\s*இல்லாமல்|direct\s*offer"
            r"|बिना\s*इंटरव्यू|कोई\s*इंटरव्यू\s*नहीं|सीधे\s*चयन)",
            re.I,
        ),
    ),
    (
        "MESSAGING_APP_ONLY",
        "Recruitment conducted over WhatsApp or Telegram messaging",
        "WhatsApp / Telegram வழியாக மட்டுமே ஆட்சேர்ப்பு நடைபெறுதல்",
        "WhatsApp / Telegram के माध्यम से भर्ती संपर्क",
        re.compile(r"\b(?:whatsapp|telegram)\b.{0,60}?(?:job|offer|interview|message|task|salary|lpa|hiring|selected|shortlisted|मैसेज|इंटरव्यू|ऑफर|வேலை|நேர்காணல்)|\b(?:message|offer|interview|task|shortlisted|contact)\b.{0,45}?\b(?:whatsapp|telegram)\b", re.I),
    ),
    (
        "UNREALISTIC_SALARY",
        "Unusually high compensation advertised for minimal effort or fresher role",
        "குறைந்த உழைப்புக்கு / அனுபவமற்றவருக்கு மிக அதிக சம்பள வாக்குறுதி",
        "कम काम या फ्रेशर के लिए अवास्तविक रूप से अधिक वेतन",
        re.compile(
            r"(?:earn\s*(?:rs\.?|₹|inr)?\s*(?:[3-9]\d{3}|[1-9]\d{4,})\s*(?:/|\s*per\s*|\s*a\s*)?(?:day|daily|hour|hourly|week)"
            r"|(?:[1-9]\s*(?:hour|hr)s?).{0,40}?(?:[3-9]\d{3,}|[1-9]\d{4,})"
            r"|(?:₹|rs\.?|inr)\s*(?:1[5-9]|[2-9]\d)\s*lpa.{0,40}?(?:fresher|12th|no\s*experience|no\s*interview|बिना\s*इंटरव्यू)"
            r"|fresher.{0,40}?(?:₹|rs\.?|inr)\s*(?:1[5-9]|[2-9]\d)\s*lpa"
            r"|(?:1|2)\s*(?:மணி\s*நேரம்|घंटे).{0,30}?(?:[4-9]\d{3,}|[1-9]\d{4,}))",
            re.I,
        ),
    ),
    (
        "URGENCY_PRESSURE",
        "High urgency or immediate-action pressure language",
        "உடனடி நடவடிக்கை எடுக்க அழுத்தம் தரும் மொழிநடை",
        "तुरंत निर्णय या भुगतान के लिए दबाव बनाने वाली भाषा",
        re.compile(r"\b(?:immediately|urgent(?:ly)?|act\s*now|last\s*chance|limited\s*slots?|expire[sd]?\s*today|lock\s*your\s*(?:seat|slot|joining)|உடனடியாக|तुरंत|अंतिम\s*मौका)\b", re.I),
    ),
    (
        "IMPERSONATION_BIG_TECH",
        "Large well-known company name mentioned in unsolicited or unusual offer phrasing",
        "பிரபல நிறுவனப் பெயர் வழக்கத்திற்கு மாறான செய்தியில் குறிப்பிடப்பட்டுள்ளது",
        "प्रसिद्ध कंपनी का नाम असामान्य ऑफर संदर्भ में दिया गया है",
        re.compile(r"\b(?:google|microsoft|amazon|tcs|infosys|wipro|cognizant|accenture|deloitte|hdfc|icici|sbi|tata|apple|meta)\b", re.I),
    ),
    (
        "MISSING_SALARY_BAND",
        "Compensation/salary band not yet disclosed",
        "சம்பள விவரம் இன்னும் தெரிவிக்கப்படவில்லை",
        "वेतन सीमा अभी स्पष्ट नहीं की गई है",
        re.compile(r"(?:has|have)\s+not\s+shared\s+(?:the\s+)?salary|salary\s+(?:band\s+)?not\s+(?:disclosed|mentioned|shared)", re.I),
    ),
]

POSITIVE_SIGNAL_PATTERNS: List[Tuple[str, re.Pattern[str]]] = [
    (
        "Structured multi-stage interview process",
        re.compile(
            r"(?:coding\s*(?:test|round)|system\s*design|technical\s*(?:round|interview|screening)|aptitude\s*test|panel\s*interview|manager\s*round|hr\s*(?:round|discussion)"
            r"|ஆன்லைன்\s*தேர்வு|நேர்காணல்\s*சுற்றுகள்|technical\s*interview|कोडिंग\s*टेस्ट|तकनीकी\s*साक्षात्कार|एचआर\s*चर्चा)",
            re.I,
        ),
    ),
    (
        "Explicitly states no fee is charged",
        re.compile(
            r"(?:no\s+fee(?:s)?\s+(?:is\s+|are\s+)?charged|zero\s+(?:application\s+)?fee|no\s+payment\s+(?:is\s+)?required|no\s+money\s+(?:asked|required)|never\s+charge|at\s+no\s+cost|without\s+any\s+fee|free\s+of\s+cost"
            r"|எந்தக்?\s*கட்டணமும்\s*இல்லை|கட்டணம்\s*இல்லை|कोई\s*शुल्क\s*नहीं|निःशुल्क)",
            re.I,
        ),
    ),
    (
        "Official careers portal / ATS / campus placement routing",
        re.compile(
            r"(?:official\s+(?:careers?|ats|portal|corporate\s+domain|website)|applicant\s+tracking|campus\s+placement\s+cell|college\s+placement\s+cell"
            r"|அதிகாரப்பூர்வ\s+careers|ஆதாரப்பூர்வ|आधिकारिक\s+करियर\s+पोर्टल)",
            re.I,
        ),
    ),
    (
        "Specific role requirements / skills listed",
        re.compile(
            r"(?:role\s*:|position\s*:|designation\s*:|skills?\s*:|experience\s*:|stipend\s*:?|location\s*:|probation\s*:|notice\s*period\s*:|திறன்கள்\s*:|पद\s*:|कौशल\s*:)",
            re.I,
        ),
    ),
]

# Phrases where user explicitly expresses lack of verifiable info or asks a neutral check
MISSING_INFO_HINTS = re.compile(
    r"(?:don'?t\s+know\s+(?:the\s+)?company|no\s+company\s+name|didn'?t\s+note\s+(?:the\s+)?company|without\s+company\s+details|missing\s+recruiter\s+details)",
    re.I,
)

NO_MONEY_QUESTION_HINTS = re.compile(
    r"(?:did\s+not\s+ask\s+for\s+money|didn'?t\s+ask\s+for\s+money|no\s+money\s+was\s+asked|haven'?t\s+asked\s+for\s+money|பணம்\s+கேட்கவில்லை|பணமும்\s+கேட்கவில்லை|पैसे\s+नहीं\s+मांगे)",
    re.I,
)

GOVT_EXAM_FEE_HINT = re.compile(
    r"(?:government[- ]?exam|state\s*psc|upsc|ssc\s+exam|rrb|ibps|official\s+exam\s+application\s+fee|\.gov\.in|\.nic\.in)",
    re.I,
)

CAREER_QUESTION_HINT = re.compile(
    r"(?:difference\s+between\s+ctc\s+and\s+in[- ]?hand|what\s+is\s+ctc|what\s+documents?\s+should\s+i\s+check|offer\s+letter\s+checklist|how\s+(?:can|do)\s+i\s+verify\s+(?:whether\s+)?a\s+recruiter|what\s+is\s+notice\s+period|what\s+is\s+a?\s*service\s*bond|explain\s+probation|ctc\s+vs\s+in[- ]?hand|interview\s+preparation\s+tips)",
    re.I,
)


def _extract_snippet(text: str, match: re.Match[str], window: int = 45) -> str:
    start = max(0, match.start() - window)
    end = min(len(text), match.end() + window)
    snippet = text[start:end].replace("\n", " ").strip()
    if start > 0:
        snippet = "..." + snippet
    if end < len(text):
        snippet = snippet + "..."
    return snippet


def _has_negated_fee_context(text: str, match: re.Match[str]) -> bool:
    """Avoid flagging legitimate statements like 'no registration fee is charged'."""
    window_start = max(0, match.start() - 25)
    window_end = min(len(text), match.end() + 25)
    context = text[window_start:window_end]
    return bool(
        re.search(
            r"\b(?:no|zero|without|never|not|don'?t\s+pay|do\s+not\s+pay)\s+(?:any\s+)?(?:registration|application|joining|training|onboarding|processing|security|background)?\s*(?:fee|fees|payment|charge|deposit)\b"
            r"|fee(?:s)?\s+(?:is|are)\s+not\s+(?:charged|required|asked)"
            r"|எந்தக்?\s*கட்டணமும்\s*இல்லை|கட்டணம்\s*இல்லை"
            r"|कोई\s*शुल्क\s*नहीं|कोई\s*फीस\s*नहीं|निःशुल्क",
            context,
            re.I,
        )
    )


def analyze_risk(text: str, prompt_injection_detected: bool = False) -> RiskAssessment:
    """Evaluate text using transparent, non-accusatory risk indicators."""
    indicators: List[IndicatorMatch] = []
    positive_signals: List[str] = []
    seen_codes = set()
    score = 0

    is_govt_exam = bool(GOVT_EXAM_FEE_HINT.search(text))
    is_career = bool(CAREER_QUESTION_HINT.search(text))

    # Match HIGH risk rules
    for code, en, ta, hi, pattern in HIGH_RISK_RULES:
        m = pattern.search(text)
        if not m:
            continue
        if code == "UPFRONT_PAYMENT":
            if _has_negated_fee_context(text, m):
                continue
            if is_govt_exam and not re.search(r"upi|personal|whatsapp|telegram", text, re.I):
                # Government exam application fees on official portals are normal; mark medium only for verification
                indicators.append(
                    IndicatorMatch(
                        code="GOVT_FEE_VERIFY",
                        severity="low",
                        label_en="Exam application fee mentioned — verify official .gov.in portal",
                        label_ta="தேர்வு விண்ணப்பக் கட்டணம் குறிப்பிடப்பட்டுள்ளது — அதிகாரப்பூர்வ .gov.in தளத்தில் சரிபார்க்கவும்",
                        label_hi="परीक्षा आवेदन शुल्क का उल्लेख — आधिकारिक .gov.in पोर्टल पर सत्यापित करें",
                        evidence=_extract_snippet(text, m),
                    )
                )
                seen_codes.add("GOVT_FEE_VERIFY")
                score += 10
                continue
        if code not in seen_codes:
            indicators.append(IndicatorMatch(code, "high", en, ta, hi, _extract_snippet(text, m)))
            seen_codes.add(code)
            score += 45

    # Match MEDIUM risk rules
    for code, en, ta, hi, pattern in MEDIUM_RISK_RULES:
        m = pattern.search(text)
        if not m:
            continue
        if code == "IMPERSONATION_BIG_TECH":
            # Mentioning a famous company is only a risk indicator if paired with another red flag
            # (e.g., Gmail, upfront payment, urgency, no interview, WhatsApp)
            if not any(
                c in seen_codes
                for c in (
                    "UPFRONT_PAYMENT",
                    "FREE_EMAIL_DOMAIN",
                    "NO_INTERVIEW_OFFER",
                    "MESSAGING_APP_ONLY",
                    "FAMOUS_NAME_PAYMENT_PRESSURE",
                    "UPI_PERSONAL_PAYMENT",
                )
            ):
                continue
        if code not in seen_codes:
            indicators.append(IndicatorMatch(code, "medium", en, ta, hi, _extract_snippet(text, m)))
            seen_codes.add(code)
            score += 22 if code != "MISSING_SALARY_BAND" else 15

    # Match positive signals
    for label, pattern in POSITIVE_SIGNAL_PATTERNS:
        if pattern.search(text):
            positive_signals.append(label)

    # Determine final label with careful uncertainty handling
    high_codes = {i.code for i in indicators if i.severity == "high"}
    med_codes = {i.code for i in indicators if i.severity == "medium"}

    if high_codes:
        label: LabelType = "HIGH_RISK"
        score = min(100, max(score, 75))
    elif MISSING_INFO_HINTS.search(text) and not med_codes:
        label = "INSUFFICIENT_INFORMATION"
        score = min(score, 30)
    elif med_codes:
        # Handle "free email + TCS" or "no interview" or "WhatsApp + 25 LPA" -> SUSPICIOUS
        label = "SUSPICIOUS"
        score = min(72, max(score, 40))
    elif is_govt_exam:
        label = "INSUFFICIENT_INFORMATION"
        score = 20
    elif is_career:
        label = "INSUFFICIENT_INFORMATION"
        score = 0
    elif len(positive_signals) >= 3:
        # Strong structured posting with official portal + interview rounds + explicit no-fee / clear role
        label = "GENUINE"
        score = max(5, 18 - len(positive_signals) * 3)
    elif len(positive_signals) == 2 and (
        re.search(r"(?:apply\s+(?:only\s+)?(?:on|via)|careers?\s+portal|careers?\s+page|placement\s+cell|official\s+ats|official\s+corporate\s+domain|அதிகாரப்பூர்வ|आधिकारिक)", text, re.I)
        and re.search(r"(?:no\s+fee|zero\s+(?:application\s+)?fee|no\s+payment|கட்டணமும்\s*இல்லை|निःशुल्क|कोई\s*शुल्क\s*नहीं)", text, re.I)
    ):
        label = "GENUINE"
        score = 12
    else:
        # Short messages like "3 interview rounds, no money asked",
        # "interview tomorrow at 10 AM using official link",
        # or "offer letter has salary, joining date, designation and HR contact"
        # lack independent verification evidence!
        label = "INSUFFICIENT_INFORMATION"
        score = 25 if positive_signals else 15

    # Slight bump only if NO_MONEY_QUESTION_HINTS is checked — never label GENUINE from absence of fee alone!
    if NO_MONEY_QUESTION_HINTS.search(text) and not high_codes and not med_codes:
        label = "INSUFFICIENT_INFORMATION"

    return RiskAssessment(
        label=label,
        risk_score=score,
        indicators=indicators,
        positive_signals=positive_signals,
        prompt_injection_detected=prompt_injection_detected,
        is_career_question=is_career,
    )
