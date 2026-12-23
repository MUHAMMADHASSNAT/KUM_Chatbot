"""Loads the sample data into the database (used by seed.py and the tests)."""
from ..extensions import db
from ..models import (FAQ, AdminUser, ChatLog, Deadline, Document, Eligibility, Fee, Feedback,
                      Program, Setting)
from . import sample_data as data
from .sample_answers_ur import (DEADLINES_UR, DOCUMENTS_UR, FAQ_ANSWERS_UR, FEE_NOTE_UR,
                                PROGRAMS_UR)


def seed_database(reset: bool = False, admin_username: str = "admin",
                  admin_password: str = "Admin@12345") -> dict:
    """Create tables and insert sample data.

    reset=True wipes all tables first (chat logs included).
    If data already exists and reset is False, nothing is changed.
    """
    if reset:
        db.drop_all()
    db.create_all()

    if Program.query.count() > 0 and not reset:
        return {"status": "skipped", "reason": "database already contains data"}

    for key, label, value in data.SETTINGS:
        db.session.add(Setting(key=key, label=label, value=value))

    code_to_program = {}
    for p in data.PROGRAMS:
        desc_ur, criteria_ur = PROGRAMS_UR.get(p["code"], ("", ""))
        program = Program(code=p["code"], name=p["name"], aliases=p["aliases"],
                          department=p["department"], seats=p["seats"], shift=p["shift"],
                          description=p["description"], description_ur=desc_ur,
                          duration="4 years (8 semesters)")
        adm, tuition, other = p["fee"]
        program.fee = Fee(admission_fee=adm, tuition_per_semester=tuition, other_charges=other,
                          notes="Sample figures. Confirm with the KUM accounts office.",
                          notes_ur=FEE_NOTE_UR)
        program.eligibility = Eligibility(min_percentage=p["min_pct"], criteria=p["criteria"],
                                          criteria_ur=criteria_ur, entry_test_required=p["test"])
        db.session.add(program)
        code_to_program[p["code"]] = program

    for title, when, session, desc in data.DEADLINES:
        title_ur, desc_ur = DEADLINES_UR.get(title, ("", ""))
        db.session.add(Deadline(title=title, date=when, session=session, description=desc,
                                title_ur=title_ur, description_ur=desc_ur))

    for name, desc, required_for in data.DOCUMENTS:
        name_ur, desc_ur, req_ur = DOCUMENTS_UR.get(name, ("", "", ""))
        db.session.add(Document(name=name, description=desc, required_for=required_for,
                                name_ur=name_ur, description_ur=desc_ur, required_for_ur=req_ur))

    db.session.flush()
    for item in data.FAQS:
        topic, question, alts, answer = item[:4]
        code = item[4] if len(item) > 4 else None
        program = code_to_program.get(code) if code else None
        db.session.add(FAQ(topic=topic, question=question, alt_questions="\n".join(alts),
                           answer=answer, answer_ur=FAQ_ANSWERS_UR.get(question, ""),
                           program_id=program.id if program else None))

    if not AdminUser.query.filter_by(username=admin_username).first():
        admin = AdminUser(username=admin_username)
        admin.set_password(admin_password)
        db.session.add(admin)

    db.session.commit()
    return {
        "status": "seeded",
        "programs": Program.query.count(),
        "faqs": FAQ.query.count(),
        "deadlines": Deadline.query.count(),
        "documents": Document.query.count(),
        "admin_username": admin_username,
    }


__all__ = ["seed_database", "ChatLog", "Feedback"]
