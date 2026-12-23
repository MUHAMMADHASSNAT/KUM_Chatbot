"""Built-in "topic intents".

Most answers come from FAQs stored in the database. A few topics, however,
are answered from STRUCTURED tables (Program, Fee, Eligibility, Deadline,
Document, Setting) so that an admin edit to, e.g., the BSCS fee is reflected
everywhere. These seed phrases teach the matcher what such questions look like.
"""

# Topics whose answer depends on which program the student means.
PROGRAM_TOPICS = {"fee", "eligibility", "programs"}

# Topics answered from structured tables.
STRUCTURED_TOPICS = {"fee", "eligibility", "deadline", "documents", "programs", "contact"}

SMALLTALK_TOPICS = {"greeting", "how_are_you", "thanks", "goodbye", "ack", "bot_identity"}

TOPIC_SEEDS = {
    "fee": [
        "fee", "fee structure", "what is the fee", "how much is the fee", "tuition fee",
        "semester fee", "fee of the program", "fee per semester", "how much does it cost",
        "cost of study", "total fee", "program fee detail", "fee kitni hai", "fees kya hai",
        "fee structure batain", "kitni fee lagti hai", "charges per semester",
    ],
    "eligibility": [
        "eligibility", "eligibility criteria", "who can apply", "am i eligible",
        "minimum marks required", "requirement for admission", "admission criteria",
        "required percentage", "qualification required", "minimum percentage",
        "eligibility kya hai", "kitne marks chahiye", "kon apply kar sakta hai",
        "admission ke liye kya requirement hai",
    ],
    "deadline": [
        "deadline", "last date", "last date to apply", "admission deadline", "important dates",
        "admission schedule", "when to apply", "when will admission close", "closing date",
        "admission dates", "akhri tareekh kab hai", "admission kab tak hain", "schedule of admission",
    ],
    "documents": [
        "documents", "required documents", "documents needed for admission",
        "which documents are required", "documents list", "what to attach with the form",
        "papers needed", "kagzat kya chahiye", "konse documents chahiye",
        "documents required at the time of admission", "what should i bring for admission",
    ],
    "programs": [
        "programs", "programs offered", "which programs are offered", "list of programs",
        "available courses", "degree programs", "what can i study", "which departments",
        "bs programs", "programs list", "konse program hain", "kya parhaya jata hai",
        "what courses do you offer",
    ],
    "contact": [
        "contact", "contact details", "phone number", "email address", "contact number",
        "how to contact the admission office", "helpline", "admission office number",
        "rabta kaise karein", "contact information", "telephone number",
    ],
    "greeting": [
        "hi", "hello", "hey", "salam", "assalam o alaikum", "assalamualaikum", "aoa",
        "good morning", "good evening", "good afternoon", "hello there",
    ],
    "thanks": ["thanks", "thank you", "thank you so much", "shukriya", "jazakallah", "thx", "great thanks"],
    "goodbye": ["bye", "goodbye", "allah hafiz", "khuda hafiz", "see you", "bye bye"],
    "bot_identity": [
        "who are you", "what are you", "are you a robot", "are you human", "tum kaun ho",
        "what can you do", "help", "how can you help me", "are you a chatbot",
    ],
}

# Strong topic words (after preprocessing). If a message contains one, intents
# of that topic get a small score bonus, so "hostel ka kharcha" goes to the
# hostel answer instead of the general fee answer.
TOPIC_KEYWORDS = {
    "hostel": {"hostel", "accommodation", "mess", "warden", "transport", "bus"},
    "scholarship": {"scholarship", "concession", "waiver", "stipend", "ehsaas", "peef", "needy"},
    "entry_test": {"test", "syllabus", "nat", "usat", "nts", "hat"},
    "merit": {"merit", "quota", "aggregate", "hafiz"},
}

# Canonical question shown when a topic is suggested ("Did you mean ...?").
TOPIC_EXAMPLES = {
    "fee": "What is the fee structure?",
    "eligibility": "What is the eligibility criteria?",
    "deadline": "What are the admission deadlines?",
    "documents": "Which documents are required?",
    "programs": "Which programs are offered?",
    "contact": "How can I contact the admission office?",
    "greeting": "Hello",
    "thanks": "Thank you",
    "goodbye": "Goodbye",
    "bot_identity": "What can you do?",
}

# Whole-message small talk, matched EXACTLY after normalisation (lower-case, no
# punctuation, no "sir"/"ji" at the edges). This is faster and more reliable
# than machine learning for very short messages like "hi" or "kaise ho".
_TALK = {
    "greeting": [
        "hi", "hii", "hiii", "hello", "helo", "hellow", "hey", "hey there", "hi there", "hello there",
        "salam", "salaam", "assalam o alaikum", "assalam u alaikum", "assalamualaikum",
        "assalam alaikum", "asalam o alaikum", "asalam alaikum", "as salam o alaikum",
        "salam alaikum", "salam o alaikum", "aoa", "adaab", "good morning", "good afternoon",
        "good evening", "hello chatbot", "hi chatbot", "hello bot",
    ],
    "how_are_you": [
        "how are you", "how r u", "how are u", "how are you doing", "hows it going",
        "kaise ho", "kese ho", "kesay ho", "kaisay ho", "kaisy ho", "kesy ho", "aap kaise hain",
        "ap kese hain", "ap kaise ho", "aap kaise ho", "ap kesy ho", "kya haal hai", "kia haal hai",
        "kya hal hai", "kia hal hai", "kya haal hain", "kia haal hain", "haal chaal", "sab theek",
        "sab theek hai", "sab khairiyat", "whats up", "kaise hain", "kese hain",
    ],
    "thanks": [
        "thanks", "thank you", "thank you so much", "thanks a lot", "thankyou", "thx", "ty",
        "shukriya", "shukria", "bohat shukriya", "bahut shukriya", "bohot shukriya",
        "jazakallah", "jazak allah", "jazakallah khair", "meherbani", "mehrbani", "thanks bot",
    ],
    "goodbye": [
        "bye", "bye bye", "goodbye", "good bye", "allah hafiz", "khuda hafiz", "see you",
        "take care", "phir milenge", "acha allah hafiz", "ok bye", "okay bye",
    ],
    "ack": [
        "ok", "okay", "okk", "k", "acha", "achha", "acha ji", "theek hai", "thik hai", "theek",
        "hmm", "hm", "great", "nice", "good", "fine", "alright", "got it", "samajh gaya",
        "samajh gayi", "zabardast", "perfect",
    ],
    "bot_identity": [
        "who are you", "what are you", "are you a robot", "are you human", "are you a bot",
        "what can you do", "help", "tum kaun ho", "tum kon ho", "aap kaun hain", "ap kon ho",
        "ap kaun ho", "aap kon hain", "kya tum robot ho", "tum kya kar sakte ho",
        "aap kya kar sakte hain", "madad",
    ],
}
SMALLTALK_EXACT = {phrase: topic for topic, phrases in _TALK.items() for phrase in phrases}

# Replies in English ("en") and Roman Urdu ("ur"). The bot replies in the
# language the student used.
SMALLTALK_REPLIES = {
    "greeting": {
        "en": "Hello! 👋 How can I help you? I am the admission chatbot of {university}.",
        "ur": ("Wa Alaikum Assalam! 👋 Main {university} ka admission chatbot hun. "
               "Bataiye, main aap ki kya madad kar sakta hun?"),
    },
    "how_are_you": {
        "en": "I'm fine, thank you! 😊 How can I help you with your admission?",
        "ur": "Main bilkul theek hun, shukriya! 😊 Bataiye, admission ke baare mein aap ki kya madad karun?",
    },
    "thanks": {
        "en": "You're welcome! Is there anything else you would like to know?",
        "ur": "Koi baat nahi! Aur kuch poochna ho to zaroor bataiye.",
    },
    "goodbye": {
        "en": "Goodbye! Best of luck with your admission. 🎓",
        "ur": "Allah Hafiz! Admission ke liye best of luck. 🎓",
    },
    "ack": {
        "en": "Great! Anything else you would like to know?",
        "ur": "Theek hai! Aur kuch poochna ho to bataiye.",
    },
    "bot_identity": {
        "en": ("I am the admission chatbot of {university}. I can answer questions about "
               "eligibility, fees, deadlines, documents, programs, scholarships, hostel, entry "
               "test, merit and contact details, in English or Roman Urdu."),
        "ur": ("Main {university} ka admission chatbot hun. Aap mujh se eligibility, fees, akhri "
               "tareekh, documents, programs, scholarship, hostel, entry test, merit aur contact "
               "ke baare mein English ya Roman Urdu mein pooch sakte hain."),
    },
}