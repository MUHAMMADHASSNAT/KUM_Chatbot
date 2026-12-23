# Kohsar University Murree: AI Admission Chatbot

A web chatbot that answers students' admission questions 24/7 (eligibility, fees, deadlines,
documents, programs, scholarships, hostel, entry test, merit, contact) in **English and Roman Urdu**,
with an **admin panel** for the admission office.

* Runs **fully offline** after installation. No paid API, no API key, no internet needed.
* Python + Flask + SQLite + scikit-learn (TF-IDF + cosine similarity).

> ⚠ **SAMPLE DATA.** The fees, dates, seats, merit and hostel figures are **examples** for a university
> project. The contact details, the Rs 1,000 application fee and the 45%/50% minimum marks come from
> public KUM admission notices, but must still be checked. Replace everything with official information
> from the KUM admission office / https://kum.edu.pk before real use (Admin panel → Knowledge base).

---

## 1. Quick start (Windows, easiest way)

1. Install **Python 3.10 or newer** from https://www.python.org/downloads/.
   On the first installer screen, **tick "Add python.exe to PATH"**, then click *Install Now*.
2. Unzip the project folder, for example to your Desktop.
3. Double-click **`run_windows.bat`**.
   * The first time, it installs the packages (needs internet once, about 2 to 5 minutes).
   * Then it loads the sample data and starts the server.
4. Open your browser at **http://127.0.0.1:5000**.

Admin panel: **http://127.0.0.1:5000/admin/login**
Username **`admin`**, password **`Admin@12345`**. Change it after the first login (top bar → *Password*).

To stop the server, close the black window or press `CTRL + C` in it.

---

## 2. Step-by-step setup (manual, to understand each step)

Open **Command Prompt** (press the Windows key, type `cmd`, press Enter) and run these commands one at a time.

```bat
:: 1. Go to the project folder (change the path if you unzipped it elsewhere)
cd %USERPROFILE%\Desktop\Kohsar_Admission_Chatbot

:: 2. Create a virtual environment (a private folder for this project's packages)
python -m venv venv

:: 3. Activate it. Your prompt will start with (venv)
venv\Scripts\activate

:: 4. Install the packages (internet needed only for this step)
pip install -r requirements.txt

:: 5. Create the database and load the sample data
python seed.py

:: 6. Start the website
python run.py
```

Now open **http://127.0.0.1:5000**.
Next time you only need steps 1, 3 and 6.

**PowerShell users:** step 3 is `venv\Scripts\Activate.ps1`. If PowerShell blocks it, run
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, or use Command Prompt instead.

### Useful commands

| What | Command |
|---|---|
| Run all automated tests | `python -m pytest -v` |
| Measure accuracy (writes `docs/accuracy_results.md`) | `python evaluate.py` |
| Reset the database to the sample data (deletes chat logs too) | `python seed.py --reset` |
| Create another admin / reset a password | `flask --app run create-admin USERNAME` |
| Use a different port | `set PORT=8080` then `python run.py` |

### Common problems

| Problem | Fix |
|---|---|
| `'python' is not recognized` | Re-install Python and tick *Add python.exe to PATH*, or use `py` instead of `python`. |
| `No module named flask` | You forgot to activate the venv (step 3). |
| Port 5000 already in use | `set PORT=5001` and run again, then open http://127.0.0.1:5001 |
| Forgot admin password | `flask --app run create-admin admin` and type a new password. |

---

## 3. Project structure

```
Kohsar_Admission_Chatbot/
├── run.py                 # starts the web server
├── seed.py                # creates the database and loads sample data
├── evaluate.py            # measures accuracy, writes docs/accuracy_results.md
├── run_windows.bat        # one-click setup + start
├── requirements.txt
├── app/
│   ├── __init__.py        # application factory (create_app), security headers
│   ├── config.py          # settings: thresholds, cookies, secret key
│   ├── extensions.py      # db, login manager, CSRF objects
│   ├── models.py          # database tables (SQLAlchemy)
│   ├── forms.py           # admin forms (Flask-WTF, CSRF included)
│   ├── nlp/
│   │   ├── preprocess.py  # cleaning, Roman Urdu mapping, spelling correction
│   │   ├── intents.py     # built-in topic phrases, keywords, small talk
│   │   ├── engine.py      # TF-IDF + cosine similarity matcher, context, fallback
│   │   └── responses.py   # builds fee/eligibility/deadline/... answers from the DB
│   ├── routes/
│   │   ├── chat.py        # chat page, /api/chat, /api/feedback
│   │   ├── auth.py        # admin login/logout/password
│   │   └── admin.py       # dashboard, CRUD, logs, unanswered, feedback
│   ├── data/
│   │   ├── sample_data.py # SAMPLE programs, fees, dates, documents, 60 FAQs
│   │   ├── sample_answers_ur.py # Roman Urdu versions of FAQs, eligibility, documents, dates, programs
│   │   └── seeder.py      # puts the sample data into the database
│   ├── templates/         # HTML (Jinja2) pages
│   └── static/            # CSS, JavaScript, Bootstrap 5 (local files)
├── tests/                 # 104 automated tests + the 20 sample questions
├── docs/
│   ├── Project_Report.md  # full project report with diagrams
│   ├── Viva_Guide.md      # simple explanations for the viva
│   └── accuracy_results.md
└── instance/              # created automatically: chatbot.db, secret_key.txt
```

## 4. Results

* **104 automated tests pass** (`python -m pytest`).
* Replies in the student's language: English question → English answer, Roman Urdu question → Roman Urdu answer. This covers FAQs, fees, eligibility criteria, documents, dates and program descriptions. Every knowledge-base form in the admin panel has optional "… in Roman Urdu" fields.
* Fast: about 6 ms per message on average; greetings take under 1 ms.
* Accuracy (`python evaluate.py`):

| Test set | Accuracy |
|---|---|
| 20 required sample questions | 20/20 = 100% (90% before tuning) |
| 22 held-out questions written after tuning (honest estimate) | 20/22 = 90.9% |
| 10 extra robustness questions | 10/10 = 100% |

See [docs/accuracy_results.md](docs/accuracy_results.md) for every question and
[docs/Project_Report.md](docs/Project_Report.md) for the full report.

## 5. How to use the admin panel

1. Log in at `/admin/login`.
2. **Dashboard:** total queries, answer rate, most asked topics and programs, open unanswered questions, feedback.
3. **Knowledge base** menu: add, edit or delete Programs, Fees, Eligibility, Deadlines, Documents, FAQs and
   Contact & settings. Changes are used by the chatbot **immediately** (no restart).
4. **Unanswered:** questions the bot was not sure about. Click **Convert to FAQ**, write the answer, save.
   The bot answers that question from then on.
5. **Chat logs / Feedback:** see every conversation and every 👍 / 👎.

Tip: when you add an FAQ, also add 3 to 5 other wordings (English and Roman Urdu) in
"Other ways students ask it". This is the easiest way to improve accuracy.
