from app.nlp import preprocess as pp


def test_roman_urdu_is_mapped_to_english_keywords():
    assert pp.base_tokens("BSCS ki fees kitni hai?") == ["bscs", "ki", "fee", "how", "much", "hai"]
    assert "document" in pp.base_tokens("kagzat kya chahiye")
    assert "scholarship" in pp.base_tokens("wazifa milta hai")
    assert "date" in pp.base_tokens("akhri tareekh")


def test_program_codes_are_joined():
    assert pp.base_tokens("bs cs fee")[0] == "bscs"
    assert pp.base_tokens("BS-SE eligibility")[0] == "bsse"
    assert pp.base_tokens("b.s it")[0] == "bsit"
    assert pp.base_tokens("B.B.A fee")[0] == "bba"


def test_plural_lemmatisation():
    assert pp.lemma("documents") == "document"
    assert pp.lemma("scholarships") == "scholarship"
    assert pp.lemma("facilities") == "facility"
    assert pp.lemma("class") == "class"


def test_spelling_correction():
    vocab = {"eligibility", "scholarship", "hostel", "computer", "math"}
    assert pp.correct_token("elegibility", vocab) == "eligibility"
    assert pp.correct_token("scholrship", vocab) == "scholarship"
    assert pp.correct_token("computr", vocab) == "computer"
    # Short words need a very close match: "match" must not become "math".
    assert pp.correct_token("match", vocab) == "match"
    # Stop words and short words are never changed.
    assert pp.correct_token("hai", vocab) == "hai"


def test_followup_detection():
    assert pp.is_followup("and its eligibility?")
    assert pp.is_followup("uski fees?")
    assert pp.is_followup("what about hostel?")
    assert not pp.is_followup("What is the fee structure?")


def test_stopwords_removed():
    assert pp.remove_stopwords(["what", "is", "the", "fee", "hai"]) == ["fee"]
