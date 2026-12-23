"""Text preprocessing for the chatbot.

Pipeline applied to every user message AND to every stored FAQ phrasing, so
both sides are compared in the same "normalised" form:

    1. lower-case, remove punctuation, join program codes ("bs cs" -> "bscs")
    2. Roman Urdu -> English keyword mapping ("kitni" -> "how much", "fees" -> "fee")
    3. light lemmatisation (plural "documents" -> "document")
    4. spelling correction against the knowledge-base vocabulary (difflib)
    5. stop-word removal (done by the engine after program detection)
"""
import difflib
import re

# --- Roman Urdu (and common SMS spellings) -> canonical English keyword -----
ROMAN_URDU_MAP = {
    # fee
    "fees": "fee", "fess": "fee", "feez": "fee", "fies": "fee", "fis": "fee",
    "kharcha": "fee", "kharchay": "fee", "kharch": "fee", "rakam": "fee",
    "paisay": "fee", "paise": "fee", "charges": "fee", "charge": "fee",
    "dues": "fee", "tuition": "fee", "cost": "fee",
    # question words
    "kitni": "how much", "kitna": "how much", "kitne": "how many", "kitnay": "how many",
    "kab": "when", "kb": "when", "kahan": "where", "kahaan": "where", "kaha": "where",
    "kya": "what", "kia": "what", "kyaa": "what",
    "kaun": "which", "kon": "which", "konsa": "which", "kaunsa": "which", "konse": "which",
    "kaunse": "which", "konsi": "which", "kaunsi": "which", "konsay": "which",
    "kaise": "how", "kaisay": "how", "kese": "how", "kesay": "how", "kaisy": "how",
    # dates
    "tak": "until", "akhri": "last", "aakhri": "last", "akhari": "last",
    "tareekh": "date", "tarikh": "date", "tareekhain": "date", "dates": "date",
    "deadlines": "deadline", "lastdate": "last date",
    "shuru": "start", "shoru": "start", "khulenge": "open", "khulay": "open", "khulega": "open",
    # admission
    "dakhla": "admission", "dakhlay": "admission", "dakhle": "admission",
    "admision": "admission", "admisson": "admission", "admissions": "admission",
    "form": "form", "farm": "form",
    # documents
    "kagzat": "document", "kaghzat": "document", "kaghazat": "document",
    "dastavezat": "document", "dastawezat": "document", "papers": "document",
    "paper": "document", "docs": "document", "doc": "document",
    # scholarship
    "wazifa": "scholarship", "wazeefa": "scholarship", "wazaif": "scholarship",
    "wazife": "scholarship", "scholorship": "scholarship", "scolarship": "scholarship",
    # hostel / living
    "rehaish": "hostel", "rihaish": "hostel", "rehaesh": "hostel", "hostal": "hostel",
    "hostle": "hostel", "hostels": "hostel",
    # test
    "imtihan": "test", "imtehan": "test", "imtihaan": "test", "entrytest": "entry test",
    # eligibility
    "shart": "eligibility", "sharait": "eligibility", "sharaait": "eligibility",
    "ahliyat": "eligibility", "qabliyat": "eligibility", "eligible": "eligibility",
    "criteria": "criteria", "requirement": "requirement", "requirements": "requirement",
    # marks
    "nambar": "marks", "numbers": "marks", "number": "number", "nmbr": "number",
    "percentage": "percentage", "fisad": "percentage", "feesad": "percentage",
    # needs
    "chahiye": "required", "chahiay": "required", "chahie": "required", "chaheye": "required",
    "zaroori": "required", "zaruri": "required", "lazmi": "required", "darkaar": "required",
    # availability
    "milta": "available", "milti": "available", "milegi": "available", "milega": "available",
    "milay": "available", "milenge": "available",
    # programs
    "programs": "program", "programmes": "program", "programme": "program",
    "courses": "program", "course": "program", "degrees": "program", "degree": "program",
    "shoba": "department", "shobay": "department", "mazameen": "subject",
    "parhai": "study", "parhna": "study", "parh": "study",
    # contact
    "rabta": "contact", "raabta": "contact", "rabita": "contact",
    # people
    "larkiyon": "girls", "larkion": "girls", "larkiyan": "girls", "larkiyo": "girls",
    "larkon": "boys", "larko": "boys", "larkay": "boys",
    # misc
    "saal": "year", "sal": "year", "jama": "submit", "jamaa": "submit",
    "qist": "installment", "aqsat": "installment", "kisht": "installment",
    "installments": "installment", "instalment": "installment", "instalments": "installment",
    "wapis": "refund", "wapsi": "refund",
    "maloomat": "information", "info": "information",
    "lana": "bring", "lane": "bring", "lani": "bring", "laana": "bring", "layen": "bring", "laen": "bring",
}

# Words that carry little meaning for intent matching (English + Roman Urdu).
STOPWORDS = {
    # English
    "a", "an", "the", "is", "are", "am", "was", "were", "be", "been", "being",
    "of", "for", "in", "on", "at", "to", "into", "with", "by", "from", "as",
    "and", "or", "but", "so", "if", "then", "than",
    "do", "does", "did", "doing", "done", "can", "could", "would", "will", "shall", "should", "may", "might",
    "i", "me", "my", "mine", "we", "our", "us", "your", "yours", "it", "its", "this", "that",
    "these", "those", "there", "here", "what", "whats", "please", "plz", "pls", "kindly",
    "tell", "know", "want", "need", "about", "also", "any", "some", "get", "give", "let",
    "sir", "madam", "mam", "dear", "ok", "okay", "uni", "university", "kohsar", "murree", "kum",
    "bs", "regarding", "related", "detail", "details", "just", "like",
    # Roman Urdu fillers
    "hai", "he", "hain", "hy", "hen", "ha", "ki", "ka", "ke", "ko", "se", "say", "me", "mein", "mai",
    "main", "mujhe", "mujhay", "mjhe", "ap", "aap", "apka", "apki", "apke", "aapka", "aapki", "aapke",
    "batain", "batayen", "bataen", "batao", "btao", "bataye", "bataiye", "btaen", "btayen",
    "ye", "yeh", "wo", "woh", "kar", "karna", "karne", "krna", "krne", "karen", "karein", "krein",
    "hota", "hoti", "hotay", "hote", "hoga", "hogi", "sakta", "sakti", "sakte", "skta", "skti", "skte",
    "raha", "rahi", "rahe", "liye", "lye", "liay", "bhi", "aur", "or", "to", "tu", "na", "nahi", "ji",
    "hum", "hm", "humein", "hamein", "koi", "kuch", "sab", "wala", "wali", "walay", "wale",
}

# Words that, on their own, do not name a topic ("what about BSSE?").
GENERIC_WORDS = {"how", "which", "when", "where", "who", "why", "information", "more", "program",
                 "overview", "detail", "admission", "explain", "describe", "study"}

# Cue words that show the message continues the previous question.
FOLLOWUP_CUES = {"its", "it", "this", "that", "same", "uska", "uski", "uske", "iska", "iski",
                 "iske", "uskay", "iskay", "isme", "usme"}
FOLLOWUP_STARTERS = {"and", "aur", "also", "then", "phir"}
FOLLOWUP_PREFIXES = ("what about", "how about", "and what about")


# Words that show a message is written in Roman Urdu (none of them is a common
# English word), used to reply in the student's own language.
ROMAN_URDU_MARKERS = {
    "hai", "hain", "hy", "hei", "ki", "ka", "ke", "kya", "kia", "kyaa", "kitni", "kitna", "kitne",
    "kab", "kahan", "kahaan", "kaise", "kaisay", "kese", "kesay", "kaisy", "kesy", "mujhe", "mujhay",
    "mjhe", "aap", "ap", "apka", "apki", "apke", "aapka", "aapki", "aapke", "hum", "humein", "kar",
    "karna", "karein", "karen", "krna", "sakta", "sakti", "sakte", "skta", "nahi", "nahin", "nai",
    "haan", "han", "jee", "ji", "theek", "thik", "shukriya", "shukria", "salam", "salaam", "assalam",
    "asalam", "assalamualaikum", "alaikum", "walaikum", "aoa", "kaun", "kon", "konsa", "konsi",
    "kaunsa", "kaunsi", "konse", "kaunse", "milta", "milti", "milega", "milegi", "chahiye", "chahie",
    "batain", "batao", "btao", "bataen", "bataiye", "batayen", "liye", "lye", "mein", "hun", "hoon",
    "tak", "wala", "wali", "bhai", "yaar", "acha", "achha", "haal", "hal", "ho", "kyun", "kyu", "koi",
    "kuch", "dakhla", "wazifa", "kagzat", "tareekh", "akhri", "parhai", "rabta", "zaroori", "lazmi",
    "hota", "hoti", "hoga", "hogi", "raha", "rahi", "bhi", "aur", "uski", "uska", "iski", "iska",
    "meherbani", "mehrbani", "khuda", "hafiz", "jazakallah", "sahulat", "kharcha", "kese", "yahan",
}
_SALAM_WORDS = {"salam", "salaam", "assalam", "asalam", "assalamualaikum", "aoa", "alaikum",
                "walaikum", "adaab"}
# Words that may open a message before the real question ("Hello, BSCS fee?").
GREETING_WORDS = _SALAM_WORDS | {"hi", "hello", "hey", "hii", "helo", "o", "u", "as", "wa",
                                 "dear", "sir", "madam", "ji", "jee", "good", "morning",
                                 "evening", "afternoon"}
_FILLER_EDGES = {"ji", "jee", "sir", "madam", "bhai", "yaar", "dear", "please", "plz", "pls"}


def _words(text: str) -> list:
    return _NON_WORD_RE.sub(" ", _APOS_RE.sub("", (text or "").lower())).split()


def is_roman_urdu(text: str) -> bool:
    """True if the message contains Roman Urdu words ("BSCS ki fees kitni hai?")."""
    return any(w in ROMAN_URDU_MARKERS for w in _words(text))


def is_salam(text: str) -> bool:
    return any(w in _SALAM_WORDS for w in _words(text))


def normalize_phrase(text: str) -> str:
    """Lower-case, no punctuation, no polite fillers at the edges.
    Used for exact small-talk lookup: "Hello sir!!" -> "hello"."""
    words = _words(text)
    while words and words[0] in _FILLER_EDGES:
        words.pop(0)
    while words and words[-1] in _FILLER_EDGES:
        words.pop()
    return " ".join(words)


def strip_greeting(text: str) -> str:
    """Remove a greeting at the start: "Assalam o alaikum, BSCS fee?" -> "BSCS fee?".
    Returns the text unchanged if it does not start with a greeting."""
    words = (text or "").split()
    i = 0
    while i < len(words) and _NON_WORD_RE.sub("", words[i].lower()) in GREETING_WORDS:
        i += 1
    if i == 0 or not any(w in _SALAM_WORDS | {"hi", "hello", "hey", "hii", "helo"}
                         for w in (_NON_WORD_RE.sub("", x.lower()) for x in words[:i])):
        return text
    return " ".join(words[i:]).lstrip(" ,.!-")


def is_followup(text: str) -> bool:
    """True when a message clearly refers back to the previous one
    ("and its eligibility?", "uski fees?", "what about hostel?")."""
    words = _NON_WORD_RE.sub(" ", _APOS_RE.sub("", (text or "").lower())).split()
    if not words:
        return False
    if words[0] in FOLLOWUP_STARTERS:
        return True
    if " ".join(words).startswith(FOLLOWUP_PREFIXES):
        return True
    return any(w in FOLLOWUP_CUES for w in words)

# Joins program codes typed with spaces/dots/dashes: "bs cs", "b.s-cs", "bs-se" -> "bscs".
_CODE_RE = re.compile(r"\bb\s*\.?\s*s\s*\.?\s*[-/]?\s*(cs|se|it)\b")
_BBA_RE = re.compile(r"\bb\s*\.\s*b\s*\.\s*a\b\.?")
_NON_WORD_RE = re.compile(r"[^a-z0-9\s]")
_APOS_RE = re.compile(r"['’`]")


def lemma(word: str) -> str:
    """Very small rule-based lemmatiser (plural -> singular)."""
    if len(word) > 4 and word.endswith("ies"):
        return word[:-3] + "y"
    if len(word) > 4 and word.endswith("s") and not word.endswith(("ss", "us", "is")):
        return word[:-1]
    return word


def base_tokens(text: str) -> list:
    """Steps 1-3: clean, map Roman Urdu, lemmatise. Keeps stop words."""
    text = (text or "").lower()
    text = _APOS_RE.sub("", text)                  # "what's" -> "whats"
    text = text.replace("&", " and ")
    text = _BBA_RE.sub("bba", text)
    text = _CODE_RE.sub(lambda m: "bs" + m.group(1), text)
    text = _NON_WORD_RE.sub(" ", text)
    tokens = []
    for raw in text.split():
        mapped = ROMAN_URDU_MAP.get(raw)
        if mapped is None:
            mapped = ROMAN_URDU_MAP.get(lemma(raw), lemma(raw))
        for part in mapped.split():
            tokens.append(part)
    return tokens


def correct_token(token: str, vocabulary: set, cutoff: float = None) -> str:
    """Step 4: fix a misspelt word by finding the closest known word.

    Only words of 4+ letters that are not already known are corrected, so
    short words and Roman Urdu fillers are never "fixed" into something else.
    """
    if (len(token) < 4 or token.isdigit() or token in vocabulary
            or token in STOPWORDS or token in ROMAN_URDU_MAP):
        return token
    if cutoff is None:
        # Short words need a closer match ("match" must not become "math").
        cutoff = 0.9 if len(token) <= 5 else 0.8
    match = difflib.get_close_matches(token, vocabulary, n=1, cutoff=cutoff)
    return match[0] if match else token


def correct_tokens(tokens: list, vocabulary: set) -> list:
    return [correct_token(t, vocabulary) for t in tokens]


def remove_stopwords(tokens: list) -> list:
    return [t for t in tokens if t not in STOPWORDS]
