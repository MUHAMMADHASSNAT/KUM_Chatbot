# Deploy online (free) — PythonAnywhere

PythonAnywhere is the best free host for this project: it runs Flask natively and
**keeps the SQLite database** (admin edits, chat logs and feedback survive restarts).
Free URL: `https://<your-username>.pythonanywhere.com`

## 1. Make an account
Sign up at https://www.pythonanywhere.com → "Pricing & signup" → **Create a Beginner account** (free).

## 2. Upload the project
1. Open the **Files** tab → upload `Kohsar_Admission_Chatbot.zip`.
2. Open a **Bash console** (Consoles tab → Bash) and run:

```bash
unzip Kohsar_Admission_Chatbot.zip
cd Kohsar_Admission_Chatbot
ls          # you should see run.py, wsgi.py, app/ ...
```

## 3. Install packages and create the database

```bash
mkvirtualenv kum-venv --python=python3.12
pip install -r requirements.txt
python seed.py --reset --username admin --password "Choose-A-Strong-Password-123"
```

Use your **own strong password** — the site is public, so never keep the default `Admin@12345`.

## 4. Create the web app
1. **Web** tab → **Add a new web app** → Next → **Manual configuration** → **Python 3.12**.
2. **Virtualenv** section: enter `kum-venv`.
3. **Code** section → click the **WSGI configuration file** link, delete everything and paste
   (replace `YOURNAME` with your PythonAnywhere username):

```python
import os, sys
path = "/home/YOURNAME/Kohsar_Admission_Chatbot"
if path not in sys.path:
    sys.path.insert(0, path)
os.chdir(path)
from wsgi import application
```

4. Optional: **Static files** section → URL `/static/` → Directory
   `/home/YOURNAME/Kohsar_Admission_Chatbot/app/static`
5. **Security** section → turn **Force HTTPS** on.
6. Click the green **Reload** button and open `https://YOURNAME.pythonanywhere.com`.

Admin panel: `https://YOURNAME.pythonanywhere.com/admin/login`

## Updating later
Upload the changed files (or a new zip), then press **Reload** in the Web tab.
Do not run `seed.py --reset` again unless you want to wipe admin changes and logs.

## Notes
- The free plan asks you to click "Run until 3 months from today" in the Web tab once every 3 months.
- The data is SAMPLE data and the site shows a notice saying so; keep that notice on a public site.

## Vercel (live demo: https://kum-chatbot.vercel.app)
The GitHub repo is connected to the Vercel project `kum-chatbot`: every `git push` to `main`
deploys automatically. Vercel finds the Flask `app` in `wsgi.py`; `vercel.json` keeps tests/docs out.

- Environment variables (Vercel → Project → Settings → Environment Variables):
  `SECRET_KEY` (random, keeps logins valid) and `ADMIN_PASSWORD` (admin login, user `admin`).
- Vercel is serverless: only `/tmp` can be written, so the app seeds a fresh SQLite database
  in `/tmp` on each cold start. **Admin edits, chat logs and feedback are temporary** and can be
  different between instances. Use PythonAnywhere (above) when admin changes must be kept.

## Other hosts
- **Render.com (free):** works with `gunicorn wsgi:application`, but the free disk is wiped
  on every restart, so admin edits and logs are lost, and the site sleeps after 15 minutes.
- **Hugging Face Spaces:** a Flask (Docker) Space needs a paid PRO account.
