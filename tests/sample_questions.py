"""The 20 evaluation questions with the topic we expect the chatbot to give.

These were written independently of the FAQ wordings in the database (none
of them is copied from an FAQ phrasing), so they test real generalisation:
different wording, spelling mistakes, Roman Urdu and out-of-scope questions.
"unknown" means the bot should NOT answer and should show the fallback instead.
"""

SAMPLE_QUESTIONS = [
    ("What is the fee of BSCS?", "fee"),
    ("BSCS ki fees kitni hai?", "fee"),
    ("fess for software engineering", "fee"),                          # typo
    ("Who can apply for BBA?", "eligibility"),
    ("BSSE ke liye kitne marks chahiye?", "eligibility"),             # Roman Urdu
    ("what is the elegibility criteria for bs english", "eligibility"),  # typo
    ("What is the last date to apply?", "deadline"),
    ("admission ki akhri tareekh kab hai", "deadline"),
    ("Which documents are required for admission?", "documents"),
    ("kagzat kon kon se lane hain", "documents"),
    ("Which programs do you offer?", "programs"),
    ("Is there any scholarship for needy students?", "scholarship"),
    ("wazifa milta hai?", "scholarship"),
    ("Do you have hostel facility for girls?", "hostel"),
    ("Is there an entry test?", "entry_test"),
    ("How is the merit calculated?", "merit"),
    ("What is the phone number of the admission office?", "contact"),
    ("Can I pay the fee in installments?", "fee"),
    ("How do I apply for admission online?", "admission_process"),
    ("What is the weather in Lahore today?", "unknown"),
]

# HELD-OUT set: written AFTER the engine was tuned on the two lists above and
# evaluated once, with no further changes. This is the honest estimate of
# accuracy on new questions (see docs/accuracy_results.md).
HELDOUT_QUESTIONS = [
    ("how much does bba cost per semester", "fee"),
    ("physics ki fees batao", "fee"),
    ("fee structure of tourism program", "fee"),
    ("can i take admission in maths with 50% marks", "eligibility"),
    ("is entry test compulsory for bs english", "entry_test"),
    ("what type of questions come in the admission test", "entry_test"),
    ("classes kab start hongi", "deadline"),
    ("when do applications close", "deadline"),
    ("do i need my domicile", "documents"),
    ("how many photos are needed", "documents"),
    ("kya yahan software engineering parhai jati hai", "programs"),
    ("do you offer mphil", "programs"),
    ("need based scholarship kaise milti hai", "scholarship"),
    ("fee concession for orphans", "scholarship"),
    ("hostel mein mess ka kharcha", "hostel"),
    ("is there a bus service", "hostel"),
    ("what percentage of entry test is counted in merit", "merit"),
    ("admission office ka email address", "contact"),
    ("what time does the admission office open", "contact"),
    ("how to make biryani", "unknown"),
    ("tell me a joke", "unknown"),
    ("who is the prime minister of pakistan", "unknown"),
]

# Extra robustness set (reported separately, not part of the 20).
EXTRA_QUESTIONS = [
    ("computr science fee structure", "fee"),
    ("hostel ka kharcha kitna hai", "hostel"),
    ("bs-cs eligibility", "eligibility"),
    ("test ka syllabus kya hai", "entry_test"),
    ("merit list kab ayegi", "merit"),
    ("where is kohsar university", "contact"),
    ("is the degree recognized by hec", "programs"),
    ("can i get refund of fee", "fee"),
    ("who won the cricket match yesterday", "unknown"),
    ("best pizza in murree", "unknown"),
]
