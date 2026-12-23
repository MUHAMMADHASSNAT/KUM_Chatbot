# Viva guide: simple explanations

Short answers to the questions examiners usually ask, with the file to show for each.

---

### 1. What does your project do, in one line?
It is a website chatbot for Kohsar University Murree that answers admission questions instantly, 24/7, in
English and Roman Urdu. The admission office updates its information through a secure admin panel.

### 2. Why did you build it?
The admission office answers the same questions again and again (fee, last date, documents). Students also ask
at night and on weekends. The chatbot answers these automatically, so staff can focus on difficult cases.

### 3. Which technologies and why?
* **Flask (Python):** small, easy web framework, ideal for a project of this size.
* **SQLite + SQLAlchemy:** SQLite is a database in a single file, so nothing needs installing. SQLAlchemy lets us
  use Python classes instead of writing SQL by hand, and it protects against SQL injection.
* **scikit-learn:** gives us TF-IDF and cosine similarity, the core NLP.
* **Bootstrap 5 (local files):** a responsive design that works on mobiles, and it works offline.
* **No paid API:** everything runs on the laptop, free and offline.

### 4. How does the chatbot understand a question? (the most important answer)
Show `app/nlp/engine.py`. Five steps:
1. **Clean the text:** small letters, remove punctuation, "bs cs" → "bscs".
2. **Roman Urdu → English:** "kitni" → "how much", "fees" → "fee", "kagzat" → "document" (`preprocess.py`).
3. **Fix spelling:** "elegibility" → "eligibility", using Python's `difflib` to find the closest known word.
4. **Find the program:** "BSCS", "computer science" → program BSCS.
5. **Compare with all stored questions using TF-IDF + cosine similarity** and pick the closest. If the score is
   at least 0.42, answer. If it is lower, say "I am not sure" and show suggestions and the contact.

### 5. What is TF-IDF?
A way to turn sentences into numbers.
* **TF (term frequency):** how often a word appears in this sentence.
* **IDF (inverse document frequency):** how rare the word is across all stored sentences.
Rare words like "hostel" get a high weight and common words like "admission" a low weight, so the important
words decide the match.

### 6. What is cosine similarity?
Each sentence becomes a vector (an arrow). Cosine similarity measures the angle between two arrows:
**1 = same meaning words, 0 = nothing in common.** Formula: cos = (A·B) / (|A| × |B|).
It ignores sentence length, so a short question can still match a longer stored question.

### 7. Why both word and character n-grams?
Word n-grams (single words and pairs, such as "last date") capture meaning. Character n-grams (pieces of 3–5
letters) still match when a word is misspelt, because most of its letter pieces stay the same.
Final score = 0.7 × word score + 0.3 × character score.

### 8. How do follow-up questions work?
The bot remembers the **last program and last topic** in the user's session (Flask session cookie).
"BSCS fee?" saves *program = BSCS, topic = fee*. "and its eligibility?" contains the word "its", so the bot
knows the question is about BSCS. "what about BSSE?" names only a program, so the bot keeps the last topic.

### 9. How does Roman Urdu work?
A dictionary of 163 Roman Urdu words and common spellings mapped to English keywords
(`ROMAN_URDU_MAP` in `preprocess.py`), plus Roman Urdu filler words removed as stop words ("hai", "ki",
"mujhe"). Many FAQs also have Roman Urdu wordings stored. So "BSCS ki fees kitni hai?" becomes "bscs fee how much".

### 9b. How does the bot reply in Roman Urdu?
It checks for Roman Urdu words such as *hai, ki, kya, kitni, mujhe, aap, salam*. If it finds any, it replies in Roman Urdu. Everything a student reads has a Roman Urdu version: FAQ answers, eligibility criteria, documents, dates, program descriptions and fee notes. The database has an extra `_ur` column for each (e.g. `criteria_ur`), and the admin can edit it. If it is empty, the English text is shown. "hello" gets *"Hello! How can I help you? I am the admission chatbot of Kohsar University Murree"*, while "salam" gets *"Wa Alaikum Assalam! Main Kohsar University Murree ka admission chatbot hun…"*

### 9c. How did you make it efficient?
1. Greetings and small talk come from a fixed dictionary, so no ML runs (under 1 ms).
2. The "did the data change?" check uses **one** database query instead of seven (3.6 ms → 0.4 ms).
3. Spelling corrections are **cached**, so each new word is corrected only once.
4. NumPy vector operations replace Python loops.
5. The TF-IDF index is rebuilt only when the admin changes data.
The result is about 6 ms per message on average.

### 10. What happens when the bot doesn't know?
It does **not guess**. If the best score is below **0.42**, or none of the words are known (e.g. "who won the
cricket match"), it replies "Sorry, I am not sure…", shows up to 3 clickable related questions and the admission
office phone, email and address. The question is saved as **unanswered** so the admin can turn it into an FAQ.

### 11. How was the threshold 0.42 chosen?
By looking at scores: correct matches mostly scored 0.5–1.0 and unrelated questions 0.05–0.41. A higher
threshold means fewer wrong answers but more "not sure" replies. A lower one means the opposite. For admissions,
a wrong answer is worse than "please contact the office", so we chose to be careful.

### 12. How do admin changes appear without restarting?
Before every answer the engine checks a **fingerprint** of the database: the number of rows and the latest
update time of each table. If anything was added, edited or deleted, it rebuilds the TF-IDF index (this takes
milliseconds). Fee, eligibility and date answers are read directly from the database every time.

### 13. How is the admin panel secured?
* **Hashed passwords:** stored as scrypt hashes with salt. Even we cannot see the real password.
* **CSRF protection:** every form and the chat API carry a secret token. Another website cannot submit forms on
  behalf of a logged-in admin.
* **Login lockout:** 5 wrong attempts → blocked for 5 minutes.
* **Login required** on every admin page, secure cookies, security headers (CSP, X-Frame-Options), protection
  against open redirects.

### 14. What is CSRF, simply?
Cross-Site Request Forgery: a bad website tricks your browser into sending a request to our site while you are
logged in (e.g. "delete FAQ"). We stop it by putting a random secret token in every form. The bad site cannot
know that token, so its request is rejected (HTTP 400).

### 15. What is hashing, and why not encryption?
Hashing is one-way: you cannot turn the hash back into the password. At login we hash the typed password and
compare the two hashes. Encryption can be reversed, so a stolen key would expose every password.

### 16. How did you test it? What is the accuracy?
* **104 automated tests** with pytest, all passing (`python -m pytest -v`).
* **20 sample questions:** 20/20 = 100% (90% on the first run, before fixes).
* **22 held-out questions** written after the fixes and run once: **90.9%**. This is the honest number for
  new questions.
* Run `python evaluate.py` to show it live.

### 17. Why is the held-out set important?
If you tune a system on the same questions you test on, the score looks better than it really is (overfitting).
New, unseen questions show the real performance.

### 18. Show the database design.
Open the ER diagram in `docs/Project_Report.md`. Program has one Fee and one Eligibility record (1-to-1). An FAQ
may belong to a program. Each ChatLog can have one Feedback. Settings hold the contact details.

### 19. Limitations?
It uses sample data, it can only answer what is stored (no reasoning or calculation), TF-IDF does not understand
synonyms it has never seen, Urdu script is not supported, and it has a simple one-step memory.

### 20. Future improvements?
Offline sentence embeddings for better understanding, Urdu script and voice input, WhatsApp integration, a merit
calculator, and connection to the admission portal for personal status.

### 21. Why not ChatGPT?
It needs internet and a paid API key. It can invent wrong fees or dates ("hallucination"), and university data
would be sent to a third party. Our bot is free, offline, explainable, and only gives answers the admission
office approved.

---

## Live demo script (2 minutes)

1. Open http://127.0.0.1:5000. Type `hello`, then `salam`, and show the English vs Roman Urdu reply. Click **Fees** (quick reply).
2. Type `BSCS ki fees kitni hai?` → BSCS fee breakdown.
3. Type `and its eligibility?` → BSCS eligibility (follow-up).
4. Type `what about BBA?` → BBA eligibility (topic remembered).
5. Type `elegibilty for bs english` → works despite the typo.
6. Type `who won the cricket match` → "not sure" + suggestions + contact. Click 👎 on any answer.
7. Open `/admin/login` (admin / Admin@12345) → Dashboard shows the queries and topics.
8. **Unanswered** → convert "who won the cricket match" or another question to an FAQ → ask it again in the chat → answered.
9. **Fees** → edit BSCS tuition → ask "BSCS fee" again → new value, no restart.
