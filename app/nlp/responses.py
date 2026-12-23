"""Builds answers for structured topics straight from the database.

Because these functions query the database on every call, an admin edit
(e.g. a new BSCS fee) shows up in the very next chatbot answer.
Each answer is available in English (lang="en") and Roman Urdu (lang="ur").
Formatting: plain text, "**bold**" and lines starting with "• ".
The browser escapes the text first, so no HTML from the database is executed.
"""
import re
from datetime import date

from ..extensions import db
from ..models import Deadline, Document, Program, Setting, ur_or_en

_SHIFT_UR = {"morning": "Subah", "evening": "Shaam", "morning & evening": "Subah aur Shaam"}
_DURATION_RE = re.compile(r"(\d+)\s*years?\s*\((\d+)\s*semesters?\)", re.I)


def shift_text(shift: str, lang: str) -> str:
    if lang == "ur":
        return _SHIFT_UR.get((shift or "").strip().lower(), shift)
    return shift


def duration_text(duration: str, lang: str) -> str:
    """"4 years (8 semesters)" -> "4 saal (8 semesters)" in Roman Urdu."""
    if lang == "ur":
        return _DURATION_RE.sub(r"\1 saal (\2 semesters)", duration or "")
    return duration

DEFAULT_SETTINGS = {
    "university_name": "Kohsar University Murree",
    "admission_phone": "051-9269171",
    "admission_email": "admissions@kum.edu.pk",
    "address": "Admission Office, Admin/Academic Block, Kashmir Point, Murree, Punjab, Pakistan",
    "website": "https://kum.edu.pk",
    "office_hours": "Monday to Friday, 9:00 AM to 4:00 PM",
    "current_session": "Spring 2027",
    "data_notice": "SAMPLE DATA for demonstration. Replace it with official information.",
}

# Fixed text of each answer in both languages.
T = {
    "en": {
        "fee_title": "Fee structure for {p}:",
        "fee_missing": "Fee details for **{p}** have not been added yet. Please contact the admission office.",
        "admission_fee": "Admission fee (one-time)",
        "tuition": "Tuition fee per semester",
        "other": "Other charges per semester (library, labs, exams)",
        "total": "Estimated first-semester total",
        "note": "Note",
        "fee_all_title": "Fee structure (tuition per semester):",
        "fee_all_line": "• {code} ({name}): {tuition} per semester + {adm} admission fee",
        "fee_all_hint": "For a full breakdown, ask about one program, e.g. \"BSCS fee\".",
        "fee_none": "Fee information has not been added yet. Please contact the admission office.",
        "elig_title": "Eligibility for {p}:",
        "elig_missing": "Eligibility for **{p}** has not been added yet. Please contact the admission office.",
        "min_marks": "Minimum marks: {pct}% in Intermediate (or equivalent)",
        "test_req": "Entry test required: {yn}",
        "yes": "Yes", "no": "No",
        "elig_general": ("**General eligibility:** at least 45% marks in Intermediate (HSSC), A-Level or "
                         "equivalent. Some programs need higher marks or specific subjects:"),
        "elig_line": "• {code}: minimum {pct}%",
        "elig_hint": "Ask about one program for its full criteria, e.g. \"BSSE eligibility\".",
        "department": "Department", "duration": "Duration", "seats": "Seats", "shift": "Shift",
        "min_elig": "Minimum eligibility: {pct}% in Intermediate",
        "tuition_short": "Tuition: {amt} per semester",
        "prog_hint": "You can ask, for example, \"its fee\" or \"its eligibility\".",
        "prog_title": "Programs offered ({n}):",
        "prog_all_hint": "Ask about any program for details, e.g. \"Tell me about BSIT\".",
        "prog_none": "Program information has not been added yet.",
        "dates_title": "Admission schedule",
        "passed": " (passed)",
        "dates_none": "Admission dates have not been announced yet. Please check again later.",
        "docs_title": "Documents required for admission:",
        "docs_none": "The list of required documents has not been added yet.",
        "office": "Admission Office, {u}",
        "phone": "Phone", "email": "Email", "address": "Address", "hours": "Office hours",
        "website": "Website",
        "contact_intro": "You can contact the admission office here:",
    },
    "ur": {
        "fee_title": "{p} ki fee ki tafseel:",
        "fee_missing": "**{p}** ki fee abhi add nahi ki gayi. Baraye meherbani admission office se rabta karein.",
        "admission_fee": "Admission fee (sirf aik dafa)",
        "tuition": "Tuition fee har semester",
        "other": "Deegar charges har semester (library, labs, exams)",
        "total": "Pehle semester ka andazan total",
        "note": "Note",
        "fee_all_title": "Fee structure (har semester ki tuition fee):",
        "fee_all_line": "• {code} ({name}): {tuition} har semester + {adm} admission fee",
        "fee_all_hint": "Poori tafseel ke liye kisi aik program ka naam likhein, maslan \"BSCS ki fees\".",
        "fee_none": "Fee ki maloomat abhi add nahi ki gayi. Baraye meherbani admission office se rabta karein.",
        "elig_title": "{p} ki eligibility (ahliyat):",
        "elig_missing": "**{p}** ki eligibility abhi add nahi ki gayi. Admission office se rabta karein.",
        "min_marks": "Kam az kam marks: Intermediate (ya equivalent) mein {pct}%",
        "test_req": "Entry test zaroori hai: {yn}",
        "yes": "Haan", "no": "Nahi",
        "elig_general": ("**Aam eligibility:** Intermediate (HSSC), A-Level ya equivalent mein kam az kam "
                         "45% marks. Kuch programs mein zyada marks ya khaas subjects chahiye:"),
        "elig_line": "• {code}: kam az kam {pct}%",
        "elig_hint": "Kisi aik program ki poori shara'it ke liye poochein, maslan \"BSSE ki eligibility\".",
        "department": "Department", "duration": "Muddat", "seats": "Seats", "shift": "Shift",
        "min_elig": "Kam az kam eligibility: Intermediate mein {pct}%",
        "tuition_short": "Tuition: {amt} har semester",
        "prog_hint": "Aap pooch sakte hain, maslan \"iski fees\" ya \"iski eligibility\".",
        "prog_title": "Pesh kiye gaye programs ({n}):",
        "prog_all_hint": "Kisi bhi program ki tafseel ke liye poochein, maslan \"BSIT ke baare mein batain\".",
        "prog_none": "Programs ki maloomat abhi add nahi ki gayi.",
        "dates_title": "Admission schedule",
        "passed": " (guzar chuki)",
        "dates_none": "Admission ki tareekhon ka abhi elaan nahi hua. Baad mein dobara check karein.",
        "docs_title": "Admission ke liye zaroori documents (kagzat):",
        "docs_none": "Zaroori documents ki list abhi add nahi ki gayi.",
        "office": "Admission Office, {u}",
        "phone": "Phone", "email": "Email", "address": "Pata", "hours": "Office timings",
        "website": "Website",
        "contact_intro": "Aap admission office se yahan rabta kar sakte hain:",
    },
}


def _t(lang):
    return T.get(lang, T["en"])


def get_settings() -> dict:
    values = dict(DEFAULT_SETTINGS)
    for s in Setting.query.all():
        if s.value is not None and s.value.strip():
            values[s.key] = s.value.strip()
    return values


def rs(amount) -> str:
    return f"Rs {int(amount or 0):,}"


def _programs(program_ids):
    if not program_ids:
        return []
    progs = [db.session.get(Program, pid) for pid in program_ids]
    return [p for p in progs if p is not None]


def program_label(p) -> str:
    return f"{p.code} ({p.name})"


# ---------------------------------------------------------------- fee
def fee_answer(program_ids=None, lang="en") -> str:
    t = _t(lang)
    progs = _programs(program_ids)
    if progs:
        parts = []
        for p in progs:
            f = p.fee
            if f is None:
                parts.append(t["fee_missing"].format(p=program_label(p)))
                continue
            lines = ["**" + t["fee_title"].format(p=program_label(p)) + "**",
                     f"• {t['admission_fee']}: {rs(f.admission_fee)}",
                     f"• {t['tuition']}: {rs(f.tuition_per_semester)}",
                     f"• {t['other']}: {rs(f.other_charges)}",
                     f"• {t['total']}: **{rs(f.first_semester_total)}**"]
            notes = ur_or_en(f, "notes", lang)
            if notes:
                lines.append(f"{t['note']}: {notes}")
            parts.append("\n".join(lines))
        return "\n\n".join(parts)

    rows = Program.query.order_by(Program.code).all()
    if not rows:
        return t["fee_none"]
    lines = ["**" + t["fee_all_title"] + "**"]
    for p in rows:
        if p.fee:
            lines.append(t["fee_all_line"].format(code=p.code, name=p.name,
                                                  tuition=rs(p.fee.tuition_per_semester),
                                                  adm=rs(p.fee.admission_fee)))
    lines.append("\n" + t["fee_all_hint"])
    return "\n".join(lines)


# ---------------------------------------------------------------- eligibility
def eligibility_answer(program_ids=None, lang="en") -> str:
    t = _t(lang)
    progs = _programs(program_ids)
    if progs:
        parts = []
        for p in progs:
            e = p.eligibility
            if e is None:
                parts.append(t["elig_missing"].format(p=program_label(p)))
                continue
            yn = t["yes"] if e.entry_test_required else t["no"]
            parts.append("**" + t["elig_title"].format(p=program_label(p)) + "**\n"
                         + ur_or_en(e, "criteria", lang) + "\n"
                         + "• " + t["min_marks"].format(pct=e.min_percentage) + "\n"
                         + "• " + t["test_req"].format(yn=yn))
        return "\n\n".join(parts)

    rows = Program.query.order_by(Program.code).all()
    lines = [t["elig_general"]]
    for p in rows:
        if p.eligibility:
            lines.append(t["elig_line"].format(code=p.code, pct=p.eligibility.min_percentage))
    lines.append("\n" + t["elig_hint"])
    return "\n".join(lines)


# ---------------------------------------------------------------- programs
def programs_answer(program_ids=None, lang="en") -> str:
    t = _t(lang)
    progs = _programs(program_ids)
    if progs:
        parts = []
        for p in progs:
            lines = [f"**{p.name} ({p.code})**"]
            description = ur_or_en(p, "description", lang)
            if description:
                lines.append(description)
            if p.department:
                lines.append(f"• {t['department']}: {p.department}")
            lines.append(f"• {t['duration']}: {duration_text(p.duration, lang)}")
            if p.seats:
                lines.append(f"• {t['seats']}: {p.seats}")
            if p.shift:
                lines.append(f"• {t['shift']}: {shift_text(p.shift, lang)}")
            if p.eligibility:
                lines.append("• " + t["min_elig"].format(pct=p.eligibility.min_percentage))
            if p.fee:
                lines.append("• " + t["tuition_short"].format(amt=rs(p.fee.tuition_per_semester)))
            parts.append("\n".join(lines))
        parts.append(t["prog_hint"])
        return "\n\n".join(parts)

    rows = Program.query.order_by(Program.code).all()
    if not rows:
        return t["prog_none"]
    lines = ["**" + t["prog_title"].format(n=len(rows)) + "**"]
    for p in rows:
        lines.append(f"• {p.code}: {p.name} ({duration_text(p.duration, lang)})")
    lines.append("\n" + t["prog_all_hint"])
    return "\n".join(lines)


# ---------------------------------------------------------------- deadlines
def deadline_answer(_program_ids=None, lang="en") -> str:
    t = _t(lang)
    rows = Deadline.query.order_by(Deadline.date).all()
    if not rows:
        return t["dates_none"]
    today = date.today()
    session = rows[0].session or get_settings().get("current_session", "")
    lines = [f"**{t['dates_title']}{(' (' + session + ')') if session else ''}:**"]
    for d in rows:
        status = t["passed"] if d.date < today else ""
        line = f"• {ur_or_en(d, 'title', lang)}: **{d.date.strftime('%d %B %Y')}**{status}"
        description = ur_or_en(d, "description", lang)
        if description:
            line += f" ({description})"
        lines.append(line)
    return "\n".join(lines)


# ---------------------------------------------------------------- documents
def documents_answer(_program_ids=None, lang="en") -> str:
    t = _t(lang)
    rows = Document.query.order_by(Document.id).all()
    if not rows:
        return t["docs_none"]
    lines = ["**" + t["docs_title"] + "**"]
    for d in rows:
        line = f"• {ur_or_en(d, 'name', lang)}"
        description = ur_or_en(d, "description", lang)
        if description:
            line += f": {description}"
        if d.required_for and d.required_for.lower() != "all programs":
            line += f" [{ur_or_en(d, 'required_for', lang)}]"
        lines.append(line)
    return "\n".join(lines)


# ---------------------------------------------------------------- contact
def contact_block(settings=None, lang="en") -> str:
    t = _t(lang)
    s = settings or get_settings()
    return ("**" + t["office"].format(u=s["university_name"]) + "**\n"
            f"• {t['phone']}: {s['admission_phone']}\n"
            f"• {t['email']}: {s['admission_email']}\n"
            f"• {t['address']}: {s['address']}\n"
            f"• {t['hours']}: {s['office_hours']}\n"
            f"• {t['website']}: {s['website']}")


def contact_answer(_program_ids=None, lang="en") -> str:
    return _t(lang)["contact_intro"] + "\n" + contact_block(lang=lang)


BUILDERS = {
    "fee": fee_answer,
    "eligibility": eligibility_answer,
    "programs": programs_answer,
    "deadline": deadline_answer,
    "documents": documents_answer,
    "contact": contact_answer,
}
