# AI-Powered University Admission Chatbot for Kohsar University Murree

**Project report**

---

## Abstract

Every admission season, university admission offices receive thousands of repetitive questions about
eligibility, fees, deadlines and required documents. Staff answer these by phone, email and in person,
which is slow for students and expensive for the university. This project builds a web-based admission
chatbot for Kohsar University Murree (KUM) that answers these questions instantly, 24 hours a day, in
English and Roman Urdu. The system uses classical Natural Language Processing (TF-IDF vectorisation and
cosine similarity) with text preprocessing, a Roman Urdu keyword lexicon, spelling correction and
conversation context to match a student's question to the right answer. It runs fully offline, with no
paid API. When its confidence is low, it does not guess: it says it is unsure, suggests related questions
and shows the admission office contact. An admin panel lets staff manage programs, fees, eligibility,
deadlines, documents and FAQs, with changes applied immediately. Staff can also review chat logs and
feedback, and turn unanswered questions into new FAQs. On 20 required sample questions the chatbot reached
100% topic accuracy (90% before tuning). On 22 held-out questions written after tuning it reached 90.9%.
All 104 automated tests pass.

---

## 1. Problem statement

* Admission offices handle large volumes of **repetitive questions** that already have fixed answers.
* Students often ask **outside office hours** (nights, weekends) and get no answer.
* Many students in Pakistan type questions in **Roman Urdu** ("BSCS ki fees kitni hai?") with spelling
  mistakes, which simple keyword search on a website cannot handle.
* Information on websites is spread across PDFs and notices, so students struggle to find **program-specific
  details** (e.g. the fee for one program).
* A wrong automatic answer about fees or deadlines can harm a student, so the system must **know when it does
  not know**.

## 2. Objectives

1. Answer admission questions instantly, 24/7, through a simple web chat interface that works on mobile.
2. Cover eligibility, fee structure, deadlines, documents, programs, scholarships, hostel, entry test, merit
   and contact details.
3. Understand differently worded questions, spelling mistakes, Roman Urdu and follow-up questions.
4. Never guess on low confidence: admit uncertainty, suggest related questions and show the contact.
5. Give the admission office a secure admin panel to update information without programming, with changes
   applied immediately.
6. Collect chat logs, unanswered questions and feedback so the knowledge base improves over time.
7. Run offline on an ordinary computer, with free and open-source tools only.

## 3. Scope

**In scope:** undergraduate admission FAQs, 8 sample BS programs, English + Roman Urdu text, single-university
deployment, admin management and analytics.
**Out of scope:** submitting applications or payments through the chatbot, Urdu script (نستعلیق), voice
input, personalised information (e.g. "what is *my* merit position?").

---

## 4. System architecture

```mermaid
flowchart LR
    subgraph Browser["Student / Admin browser"]
        UI["Chat page<br>HTML + Bootstrap 5 + JS"]
        AP["Admin panel<br>HTML forms"]
    end
    subgraph Flask["Flask web server (Python)"]
        CR["Chat routes<br>/api/chat, /api/feedback"]
        AR["Admin routes<br>login, CRUD, logs"]
        SEC["Security<br>CSRF, hashed passwords,<br>login lockout, headers"]
        subgraph NLP["NLP engine"]
            PRE["Preprocessing<br>clean, Roman Urdu map,<br>lemmatise, spell-correct"]
            ENT["Program detection<br>BSCS, computer science..."]
            TF["TF-IDF vectors<br>word + character n-grams"]
            COS["Cosine similarity<br>+ keyword boosting"]
            DEC{"Score ≥ 0.42?"}
            CTX["Conversation context<br>last program + topic"]
        end
        RB["Answer builder<br>reads live data"]
    end
    DB[("SQLite database<br>SQLAlchemy ORM")]

    UI -- "JSON (fetch) + CSRF token" --> CR
    AP -- "HTML forms + CSRF token" --> AR
    CR --> PRE --> ENT --> TF --> COS --> DEC
    CTX <--> DEC
    DEC -- yes --> RB
    DEC -- no --> FB["Fallback:<br>not sure + suggestions + contact"]
    RB --> DB
    AR --> DB
    CR -- "log every chat" --> DB
    DB -. "change detected → rebuild index" .-> TF
```

**Layers**

| Layer | Technology | Responsibility |
|---|---|---|
| Presentation | HTML5, CSS, JavaScript, Bootstrap 5 (local files) | Chat window, quick replies, typing indicator, timestamps, feedback buttons, admin pages |
| Application | Python 3, Flask 3, Flask-Login, Flask-WTF | Routing, sessions, authentication, CSRF, forms |
| NLP | scikit-learn, NumPy, Python `difflib` | Preprocessing, TF-IDF, cosine similarity, decisions |
| Data | SQLite + SQLAlchemy ORM | Knowledge base, chat logs, feedback, admin users |

**Request flow for one question**

1. The browser sends `{"message": "BSCS ki fees kitni hai?"}` to `POST /api/chat` with the CSRF token in a header.
2. The engine checks whether the knowledge base changed since the last request, and rebuilds the TF-IDF index if so.
3. The engine preprocesses the message, detects programs, scores all intents and decides.
4. The answer is built (live from the database for fees, eligibility and similar topics), saved in `chat_log`
   and returned as JSON with a timestamp, confidence, suggestions and the log id used for 👍/👎 feedback.

---

## 5. Database design (ER diagram)

```mermaid
erDiagram
    PROGRAM ||--o| FEE : "has"
    PROGRAM ||--o| ELIGIBILITY : "has"
    PROGRAM |o--o{ FAQ : "may relate to"
    CHAT_LOG ||--o| FEEDBACK : "receives"

    PROGRAM {
        int id PK
        string code UK "BSCS"
        string name
        string aliases "cs, computer science"
        string department
        string duration
        int seats
        string shift
        text description
        datetime updated_at
    }
    FEE {
        int id PK
        int program_id FK, UK
        int admission_fee
        int tuition_per_semester
        int other_charges
        string notes
        datetime updated_at
    }
    ELIGIBILITY {
        int id PK
        int program_id FK, UK
        int min_percentage
        text criteria
        bool entry_test_required
        datetime updated_at
    }
    FAQ {
        int id PK
        string topic
        string question
        text alt_questions "one wording per line"
        text answer
        int program_id FK "nullable"
        bool active
        datetime updated_at
    }
    DEADLINE {
        int id PK
        string title
        date date
        string session
        string description
        datetime updated_at
    }
    DOCUMENT {
        int id PK
        string name
        string description
        string required_for
        datetime updated_at
    }
    SETTING {
        int id PK
        string key UK "admission_phone"
        string label
        text value
        datetime updated_at
    }
    ADMIN_USER {
        int id PK
        string username UK
        string password_hash "scrypt, salted"
        datetime created_at
    }
    CHAT_LOG {
        int id PK
        string session_id
        string user_message
        text bot_response
        string topic
        string intent_key
        string programs
        float confidence
        bool answered
        bool resolved
        datetime created_at
    }
    FEEDBACK {
        int id PK
        int chat_log_id FK, UK
        int rating "+1 or -1"
        datetime created_at
    }
```

**Design notes**

* `FEE` and `ELIGIBILITY` are **one-to-one** with `PROGRAM` (unique `program_id`). Deleting a program deletes
  them too (cascade). FAQs linked to a deleted program become general FAQs (`program_id = NULL`).
* **Roman Urdu columns** (omitted from the diagram for readability): `FAQ.answer_ur`, `ELIGIBILITY.criteria_ur`,
  `PROGRAM.description_ur`, `FEE.notes_ur`, `DEADLINE.title_ur / description_ur`,
  `DOCUMENT.name_ur / description_ur / required_for_ur`. They are optional. When one is empty, the English value is used.
* `alt_questions` stores extra wordings so that one FAQ can be matched by many phrasings.
* Every knowledge-base table has `updated_at`. The engine uses the **row count + newest `updated_at`** of each
  table as a fingerprint, so any add, edit or delete triggers an automatic index rebuild.
* `CHAT_LOG.answered = false` marks unanswered questions. `resolved` records that an admin handled them
  (converted to an FAQ or dismissed).

---

## 6. Use case diagram

```mermaid
flowchart LR
    S(["👤 Student"])
    A(["👤 Admission officer<br>(Admin)"])

    subgraph System["Admission Chatbot System"]
        UC1(["Ask admission question<br>(English / Roman Urdu)"])
        UC2(["Use quick-reply buttons"])
        UC3(["Ask follow-up question"])
        UC4(["View suggestions & contact<br>when bot is unsure"])
        UC5(["Rate answer 👍 / 👎"])
        UC6(["Log in / log out"])
        UC7(["Manage programs, fees,<br>eligibility, deadlines, documents"])
        UC8(["Manage FAQs"])
        UC9(["Edit contact & settings"])
        UC10(["View dashboard"])
        UC11(["View chat logs & feedback"])
        UC12(["Convert unanswered<br>question to FAQ"])
        UC13(["Change password"])
    end

    S --- UC1
    S --- UC2
    S --- UC3
    S --- UC5
    UC1 -. "«extend»" .-> UC4
    A --- UC6
    A --- UC7
    A --- UC8
    A --- UC9
    A --- UC10
    A --- UC11
    A --- UC12
    A --- UC13
    UC7 -. "«include»" .-> UC6
    UC12 -. "«include»" .-> UC8
```

| Use case | Actor | Main flow |
|---|---|---|
| Ask question | Student | Types a question → bot shows typing indicator → answer with time and 👍/👎 |
| Follow-up | Student | Asks "BSCS fee?" then "and its eligibility?" → bot answers for BSCS |
| Unsure answer | Student | Bot says it is not sure, shows up to 3 clickable suggestions and the office contact |
| Manage knowledge base | Admin | Log in → Knowledge base → Add / Edit / Delete → saved → used in the next answer |
| Convert unanswered | Admin | Unanswered → Convert to FAQ → write answer → save → question marked resolved |

---

## 7. NLP method

The chatbot is a **retrieval-based** system: it does not generate text, it finds the best stored answer.
This is safer for admissions, because every answer was written or approved by the admission office.

### 7.1 Knowledge representation: intents

An **intent** is one thing a student may want. There are two kinds:

* **FAQ intents** (60 in the sample data). Each has a question, several alternative wordings and an answer.
* **Topic intents** for structured topics (fee, eligibility, deadline, documents, programs, contact), plus
  small talk (greeting, thanks, goodbye, "who are you"). Their answers are **built live from database tables**,
  so changing a fee in one place updates every answer.

### 7.2 Preprocessing pipeline

The same pipeline is applied to stored phrasings and to user messages:

| Step | Example |
|---|---|
| 1. Lower-case, remove punctuation, join program codes | `"BS-CS ki Fees?"` → `bscs ki fees` |
| 2. Roman Urdu → English keyword lexicon (163 entries) | `kitni` → `how much`, `fees` → `fee`, `kagzat` → `document`, `wazifa` → `scholarship` |
| 3. Light lemmatisation (plural → singular) | `documents` → `document`, `facilities` → `facility` |
| 4. Spelling correction with `difflib` against the knowledge-base vocabulary | `elegibility` → `eligibility`, `computr` → `computer` (short words need a 0.9 match, so `match` ≠ `math`) |
| 5. Program detection (longest alias first) | `software engineering` → program BSSE, removed from the text |
| 6. Stop-word removal (English + Roman Urdu fillers) | removes `is, the, ki, hai, mujhe, batain` … |

Result: `"BSCS ki fees kitni hai?"` → program **BSCS** + content words **`fee how much`**.

### 7.3 TF-IDF vectorisation

**TF-IDF** (Term Frequency × Inverse Document Frequency) turns text into numbers. A word gets a high weight if it
appears in this phrase (TF) but in few other phrases (IDF). Rare, informative words such as *hostel* therefore
count more than common words such as *admission*.

Two vectorisers are fitted on all stored phrasings:

* **Word n-grams (1–2)**: captures meaning, e.g. "last date", "entry test".
* **Character n-grams (3–5, word-bounded)**: adds tolerance to spelling variants that step 4 did not fix.

### 7.4 Cosine similarity and the decision rule

For the user's vector **q** and each stored phrasing vector **p**:

  cos(q, p) = (q · p) / (‖q‖ ‖p‖), which ranges from 0 (nothing in common) to 1 (same direction).

score(phrase) = 0.7 × cos_word + 0.3 × cos_char. An intent's score is the **maximum** over its phrasings. Two
small adjustments follow:

* **Keyword boosting (+0.15):** strong topic words (`hostel`, `scholarship`, `merit`, `test`…) boost intents
  of that topic. Then "hostel ka kharcha" goes to hostel charges, not the general fee table.
* **Program matching:** a program-specific FAQ gets +0.05 when the same program is mentioned, and ×0.85 when a
  different one is.

**Decision:**

1. If no meaningful word is known to the knowledge base (e.g. "who won the cricket match") → **fallback**.
2. If the best score **≥ 0.42** → answer with that intent.
3. Otherwise → **fallback**: "Sorry, I am not sure…" + up to 3 suggestions (intents scoring ≥ 0.12) + contact
   details. The question is logged as **unanswered** for the admin.

The threshold 0.42 was chosen by inspecting scores. Correct matches usually score 0.5–1.0, and out-of-scope
questions score 0.05–0.41.

### 7.5 Conversation context (follow-ups)

The Flask session stores `{program_ids, topic}` after each answer.

* A message naming **only a program** ("what about BSSE?") reuses the **last topic**.
* A message with a **follow-up cue** ("its", "uski", "and …", "what about …") and a program-dependent topic
  ("eligibility") reuses the **last program**.
* A complete new question ("What is the fee structure?") does **not** reuse the old program. It shows all
  programs.

```
Student: BSCS fee?               → Fee structure for BSCS
Student: and its eligibility?    → Eligibility for BSCS
Student: what about BSSE?        → Eligibility for BSSE
Student: uski fees?              → Fee structure for BSSE
```

### 7.6 Small talk and replying in the student's language

* **Language detection:** if the message contains Roman Urdu marker words (*hai, ki, kya, kitni, mujhe, aap, kaise, shukriya, salam* …), the reply is in Roman Urdu; otherwise it is in English.
* **Small talk** ("hello", "salam", "kaise ho", "shukriya", "ok", "tum kaun ho") is matched **exactly** against a fixed table after normalisation (lower-case, no punctuation, no "sir/ji" at the edges). No machine learning is needed, so it is instant and never confused with an admission topic.
  * "hello" → *Hello! 👋 How can I help you? I am the admission chatbot of Kohsar University Murree.*
  * "salam" → *Wa Alaikum Assalam! 👋 Main Kohsar University Murree ka admission chatbot hun. Bataiye, main aap ki kya madad kar sakta hun?*
* **Greeting + question** ("Assalam o alaikum, BSCS ki fees?"): the greeting is removed, the question is answered, and the reply starts with a short greeting.
* **Bilingual answers (the bot replies in the language the student used):** every text field shown to students has an optional Roman Urdu twin: `FAQ.answer_ur`, `Eligibility.criteria_ur`, `Document.name_ur / description_ur / required_for_ur`, `Deadline.title_ur / description_ur`, `Program.description_ur` and `Fee.notes_ur`. All sample data is translated. Fixed labels ("Kam az kam marks", "Muddat", "Shift: Subah") come from Roman Urdu templates, and the fallback is bilingual. If a Roman Urdu field is left empty, the English text is used, so nothing is ever missing. Old databases get the new columns automatically at start-up (a small built-in migration).

### 7.7 Efficiency

| Optimisation | Effect (measured) |
|---|---|
| Knowledge-base change check reads all 7 tables in **one** `UNION ALL` query instead of 7 queries | 3.6 ms → 0.4 ms per message |
| Small talk answered from a dictionary before any NLP | about 0.6 ms per greeting |
| Spelling-correction results cached per word | `difflib` runs once per new word |
| Score adjustments vectorised with NumPy arrays instead of Python loops | faster with many FAQs |
| TF-IDF index rebuilt only when the data actually changes | no work on normal requests |

Average over 275 test messages: **about 6 ms per message** on an ordinary laptop.

### 7.8 Live updates without restart

Before each answer, the engine computes a fingerprint (row count + latest `updated_at` of each knowledge-base
table). If it changed, the engine rebuilds the TF-IDF index, which takes milliseconds for hundreds of FAQs.
Structured answers (fees, dates, …) are always read straight from the database.

### 7.9 Why not a large language model?

LLMs need paid APIs or powerful GPUs. They do not run offline on a normal PC, and they can **hallucinate**
fees or dates. TF-IDF is fast, explainable ("this question matched FAQ #16 with score 0.81"), runs on any
computer and only returns approved answers.

---

## 8. Security

| Threat | Protection |
|---|---|
| Password theft | Passwords stored as salted **scrypt** hashes (`werkzeug.security`), never in plain text |
| Cross-Site Request Forgery | **Flask-WTF CSRFProtect** on every POST (forms and the JSON API via `X-CSRFToken` header) |
| Brute-force login | 5 failed attempts per IP → 5-minute lock (HTTP 429) |
| Session fixation / hijacking | Session cleared on login, HttpOnly + SameSite cookies, Flask-Login "strong" protection, 8-hour lifetime |
| Unauthorised access | `@login_required` on every `/admin` route via `before_request` |
| Cross-site scripting (XSS) | Jinja2 auto-escaping; chat JS escapes text before formatting; Content-Security-Policy `script-src 'self'` |
| Open redirect after login | `next` parameter accepted only for local paths |
| Clickjacking | `X-Frame-Options: DENY`, `frame-ancestors 'none'` |
| SQL injection | All queries via SQLAlchemy ORM (parameterised) |
| Tampering with feedback | A student can only rate answers from their own session |

---

## 9. Testing

### 9.1 Automated tests (pytest), 104 tests, all passing

| File | What it checks |
|---|---|
| `test_preprocess.py` | Roman Urdu mapping, program code joining, lemmatisation, spelling correction, follow-up cues |
| `test_engine.py` | 20 sample questions (each one + overall accuracy), held-out and extra accuracy, follow-ups, fallback, live update after add/edit/delete |
| `test_api.py` | Chat page, local Bootstrap, chat API, logging, feedback (incl. session ownership), CSRF on API, security headers |
| `test_language.py` | Greetings and small talk, salam → Roman Urdu reply, language detection, Roman Urdu answers for fees/eligibility/documents/dates/programs/FAQs/fallback, English answers stay English, fallback to English when a translation is empty, greeting + question, admin edit of the Roman Urdu answer, automatic upgrade of an old database |
| `test_admin.py` | Login required, hashed passwords, wrong password, lockout, open-redirect block, CSRF on login, every admin page, FAQ/fee/deadline/program/setting CRUD reflected in answers, duplicate fee rejected, unanswered → FAQ, dismiss, change password |

Run: `python -m pytest -v`

### 9.2 Accuracy evaluation

Metric: **topic accuracy**, the share of questions where the bot's topic equals the expected topic. For
out-of-scope questions the correct result is `unknown` (the bot refuses and shows the fallback). Run
`python evaluate.py` to reproduce.

| Test set | Result |
|---|---|
| 20 required sample questions (English, Roman Urdu, typos, 1 out-of-scope) | **20/20 = 100%** (first run before tuning: 18/20 = 90%) |
| 22 held-out questions, written after tuning and run once | **20/22 = 90.9%** |
| 10 extra robustness questions | **10/10 = 100%** |

**Honest interpretation:** after the first run, three fixes were made because of the observed errors: a
stricter spelling-correction cutoff for short words, an "all words unknown" guard, and keyword boosting. The
20-question score is therefore optimistic. The **held-out score of 90.9%** is the fair estimate for new
questions. The two held-out errors were:

* "how many photos are needed": the documents FAQs do not contain the word *photo* (it exists only in the
  Document table, which is not indexed as phrases). It matched an unrelated FAQ.
* "what percentage of entry test is counted in merit": this overlaps two topics. Keyword boosting raised both
  *entry_test* and *merit*, and *entry_test* won.

Both are fixed by adding wordings to FAQs in the admin panel. This is exactly the improvement loop the
"Unanswered" and "Feedback" pages support.

The full per-question table is in `docs/accuracy_results.md`.

### 9.3 Manual / end-to-end testing

The running server was tested over HTTP with real CSRF tokens. The checks covered greeting, a Roman Urdu fee
question, follow-up eligibility, switching program, a hostel question, out-of-scope fallback, feedback
submission, admin login and loading all 12 admin pages (all HTTP 200).

---

## 10. Limitations

1. **Sample data:** the fees, dates, seats, merit and hostel figures are examples and must be replaced with
   official KUM information.
2. **Retrieval only:** the bot can only answer what is in the knowledge base. It cannot reason, calculate
   ("what is my aggregate if I got 800 marks?") or combine facts in new ways.
3. **Bag-of-words:** TF-IDF ignores word order and deeper meaning. Synonyms not in the lexicon (e.g. "photos"
   vs "photographs") can be missed. Negation ("not eligible") is not understood.
4. **Roman Urdu lexicon:** 163 hand-written mappings. Unusual spellings outside the lexicon depend on
   character n-grams and may fail. Urdu script is not supported.
5. **Roman Urdu needs manual translation:** an admin who adds new data must also fill in the Roman Urdu fields; otherwise the English text appears inside a Roman Urdu reply. Proper names (program and department names) are not translated.
6. **Simple context:** only the last program and topic are remembered. Complex multi-turn dialogue is not handled.
7. **Small evaluation:** 52 test questions in total. A larger set of real student questions is needed for a
   reliable accuracy estimate.
8. **Single server, SQLite:** suitable for a department or a pilot. A large public launch should use
   PostgreSQL, a production WSGI server (e.g. Waitress/Gunicorn) and HTTPS.
9. The login lockout is stored in memory and resets when the server restarts.

## 11. Future work

1. **Sentence embeddings** (e.g. a small multilingual Sentence-Transformer running locally) to understand
   synonyms and meaning beyond shared words, while staying offline.
2. **Urdu script and voice input** (speech-to-text) for wider accessibility.
3. **Active learning:** automatically suggest new FAQ wordings from 👎 feedback and unanswered logs.
4. **WhatsApp / Facebook Messenger integration** through their official APIs, reusing the same engine.
5. **Personalised answers** by connecting to the admission portal (application status, merit position) with
   student login.
6. **Merit calculator** and **program recommender** based on a student's marks and interests.
7. **Analytics:** trends over the admission season and peak-hour reports for staff planning.
8. **Production deployment:** HTTPS, PostgreSQL, Waitress/Gunicorn, regular backups, role-based admin accounts.

## 12. Conclusion

The project delivers a working, offline, free admission chatbot for Kohsar University Murree. It answers common
questions in English and Roman Urdu, handles follow-ups and spelling mistakes, and avoids wrong answers by
refusing to guess at low confidence. The secure admin panel keeps the knowledge base current without
programming, and the unanswered-question and feedback loop improves the bot over time. With official data
loaded, it can take a large share of repetitive queries off the admission office.

---

## Appendix A: Technology list

Python 3.12 · Flask 3 · Flask-SQLAlchemy · SQLite · Flask-Login · Flask-WTF / WTForms · scikit-learn
(TfidfVectorizer, cosine_similarity) · NumPy · difflib · Bootstrap 5.3 (local) · vanilla JavaScript (fetch API)
· pytest.

## Appendix B: Sources for the real details in the sample data

* KUM admission notices (2025–2026) via ilmkidunya.com, result.pk and pakadmissions.com: Rs 1,000 application
  fee, 45% minimum (50% for BSCS/BSSE), admissions@kum.edu.pk, 051-9269171, Admin/Academic Block, Kashmir Point.
* HEC university listing: Kohsar University Murree, near Kashmir Point, Murree.
* Official website: https://kum.edu.pk (verify all information here before real use).
