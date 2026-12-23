"""The chatbot's NLP engine: TF-IDF + cosine similarity intent matching.

How one message is answered (simple version for the viva):

0. Detect the language (English or Roman Urdu). The reply uses the same one.
1. Small talk ("hello", "salam", "kaise ho", "shukriya") is answered at once
   from a fixed table, without any machine learning (fast and exact).
2. Preprocess the message (Roman Urdu mapping, spelling correction, ...).
3. Find program names in it ("BSCS", "computer science", "bs-cs" ...).
4. Turn the remaining words into a TF-IDF vector and compare it, with cosine
   similarity, to every stored phrasing (FAQ questions + built-in topic phrases).
5. The best-matching intent wins IF its score >= the confidence threshold.
   Otherwise the bot does NOT guess: it says it is unsure, suggests the closest
   questions and shows the admission office contact.
6. A small "context" (last program + last topic) is kept per user so that
   follow-ups like "and its eligibility?" work.

The index is rebuilt automatically whenever the knowledge base changes
(see _signature), so admin edits show up without restarting the server.
"""
import threading
from dataclasses import dataclass, field

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sqlalchemy import func, literal, select, union_all

from ..extensions import db
from ..models import FAQ, Deadline, Document, Eligibility, Fee, Program, Setting
from . import preprocess as pp
from . import responses
from .intents import (PROGRAM_TOPICS, SMALLTALK_EXACT, SMALLTALK_REPLIES, SMALLTALK_TOPICS,
                      TOPIC_EXAMPLES, TOPIC_KEYWORDS, TOPIC_SEEDS)

KB_MODELS = (FAQ, Program, Fee, Eligibility, Deadline, Document, Setting)
EMPTY = "__empty__"


@dataclass
class Intent:
    key: str            # "faq:12" or "topic:fee"
    kind: str           # "faq" | "topic"
    topic: str
    label: str          # question text used for suggestions
    answer: str = ""    # FAQ answer (topic answers are built live)
    answer_ur: str = "" # optional Roman Urdu FAQ answer
    program_id: int = None


@dataclass
class ChatResult:
    reply: str
    topic: str
    confidence: float
    answered: bool
    intent_key: str = None
    program_ids: list = field(default_factory=list)
    suggestions: list = field(default_factory=list)
    context: dict = field(default_factory=dict)
    show_contact: bool = False
    lang: str = "en"


class ChatEngine:
    WORD_WEIGHT = 0.7          # word n-grams carry meaning ...
    CHAR_WEIGHT = 0.3          # ... character n-grams add spelling tolerance
    KEYWORD_BONUS = 0.15

    def __init__(self, threshold=0.42, suggestion_min=0.12):
        self.threshold = threshold
        self.suggestion_min = suggestion_min
        self._lock = threading.Lock()
        self._signature_value = None
        self._signature_query = union_all(*[
            select(literal(m.__name__), func.count(m.id), func.max(m.updated_at))
            for m in KB_MODELS])
        self.intents = []

    # ------------------------------------------------------------ index
    def _signature(self):
        """A cheap fingerprint of the knowledge base: row count + newest
        update time of each table, read in ONE query. Any add/edit/delete
        changes it."""
        rows = db.session.execute(self._signature_query).all()
        return tuple((name, count, str(newest)) for name, count, newest in rows)

    def ensure_index(self):
        sig = self._signature()
        if sig != self._signature_value:
            with self._lock:
                if sig != self._signature_value:
                    self._build()
                    self._signature_value = sig

    def _build(self):
        # Program aliases ------------------------------------------------
        aliases = []
        vocabulary = set()
        program_names = {}
        for p in Program.query.all():
            program_names[p.id] = p.code
            for name in {p.code, p.name, *p.alias_list()}:
                toks = tuple(pp.base_tokens(name))
                if toks:
                    aliases.append((toks, p.id))
                    vocabulary.update(toks)
        # Longest aliases first, so "software engineering" beats "software".
        aliases.sort(key=lambda a: -len(a[0]))
        self.program_aliases = aliases
        self.program_names = program_names

        # Intents and their phrasings ------------------------------------
        intents, phrases, owners = [], [], []
        for topic, seeds in TOPIC_SEEDS.items():
            intents.append(Intent(key=f"topic:{topic}", kind="topic", topic=topic,
                                  label=TOPIC_EXAMPLES.get(topic, topic)))
            for s in seeds:
                phrases.append(s)
                owners.append(len(intents) - 1)
        for faq in FAQ.query.filter_by(active=True).order_by(FAQ.id).all():
            intents.append(Intent(key=f"faq:{faq.id}", kind="faq", topic=faq.topic,
                                  label=faq.question, answer=faq.answer,
                                  answer_ur=(faq.answer_ur or "").strip(),
                                  program_id=faq.program_id))
            for q in faq.phrasings():
                phrases.append(q)
                owners.append(len(intents) - 1)

        token_lists = [pp.base_tokens(ph) for ph in phrases]
        for toks in token_lists:
            vocabulary.update(toks)
        self.vocabulary = {w for w in vocabulary if w not in pp.STOPWORDS}
        self._spell_cache = {}

        docs = []
        for toks in token_lists:
            _, remaining = self._detect_programs(toks)
            content = pp.remove_stopwords(remaining)
            docs.append(" ".join(content) if content else EMPTY)

        word_vec = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True,
                                   token_pattern=r"(?u)\b\w+\b")
        char_vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True)
        self.word_matrix = word_vec.fit_transform(docs)
        self.char_matrix = char_vec.fit_transform(docs)
        self.word_vectorizer, self.char_vectorizer = word_vec, char_vec
        self.intents = intents
        self.owners = np.array(owners)
        # Arrays used for fast (vectorised) score adjustments.
        self.intent_programs = np.array([i.program_id or 0 for i in intents])
        self.intent_topics = np.array([i.topic for i in intents])

    # ------------------------------------------------------------ helpers
    def _detect_programs(self, tokens):
        """Return (program_ids, tokens without the program words)."""
        used = [False] * len(tokens)
        found = []
        for alias, pid in self.program_aliases:
            n = len(alias)
            if n > len(tokens):
                continue
            for i in range(len(tokens) - n + 1):
                if not any(used[i:i + n]) and tuple(tokens[i:i + n]) == alias:
                    for j in range(i, i + n):
                        used[j] = True
                    found.append((i, pid))
        ordered = []
        for _, pid in sorted(found):
            if pid not in ordered:
                ordered.append(pid)
        remaining = [t for t, u in zip(tokens, used) if not u]
        return ordered, remaining

    def _correct(self, token):
        """Spelling correction with a cache, so each word is corrected only once."""
        hit = self._spell_cache.get(token)
        if hit is None:
            hit = pp.correct_token(token, self.vocabulary)
            if len(self._spell_cache) < 20000:
                self._spell_cache[token] = hit
        return hit

    def analyse(self, message):
        """Preprocess a message. Returns (program_ids, content_tokens)."""
        tokens = [self._correct(t) for t in pp.base_tokens(message)]
        program_ids, remaining = self._detect_programs(tokens)
        return program_ids, pp.remove_stopwords(remaining)

    def _score(self, content_tokens, program_ids):
        text = " ".join(content_tokens) if content_tokens else EMPTY
        word_sim = cosine_similarity(self.word_vectorizer.transform([text]), self.word_matrix)[0]
        char_sim = cosine_similarity(self.char_vectorizer.transform([text]), self.char_matrix)[0]
        phrase_scores = self.WORD_WEIGHT * word_sim + self.CHAR_WEIGHT * char_sim

        scores = np.zeros(len(self.intents))
        np.maximum.at(scores, self.owners, phrase_scores)   # best phrasing per intent

        # Keyword boosting: a strong topic word ("hostel", "scholarship") means
        # that topic, even if generic words ("fee", "how much") also match.
        boosted = [topic for topic, words in TOPIC_KEYWORDS.items()
                   if any(t in words for t in content_tokens)]
        if boosted:
            scores[np.isin(self.intent_topics, boosted)] += self.KEYWORD_BONUS

        # A program-specific FAQ fits better when the same program is mentioned.
        if program_ids:
            specific = self.intent_programs > 0
            same = np.isin(self.intent_programs, program_ids)
            scores[specific & same] += 0.05
            scores[specific & ~same] *= 0.85
        return scores

    def _suggestions(self, scores, exclude_index=None, limit=3):
        out = []
        for i in np.argsort(-scores):
            if len(out) >= limit or scores[i] < self.suggestion_min:
                break
            intent = self.intents[i]
            if i == exclude_index or intent.topic in SMALLTALK_TOPICS:
                continue
            if intent.label not in out:
                out.append(intent.label)
        return out

    @staticmethod
    def _smalltalk_reply(topic, lang, settings):
        return SMALLTALK_REPLIES[topic][lang].format(university=settings["university_name"])

    # ------------------------------------------------------------ main
    def respond(self, message, context=None) -> ChatResult:
        context = dict(context or {})
        settings = responses.get_settings()
        lang = "ur" if pp.is_roman_urdu(message) else "en"

        # Step 1: pure small talk is answered from a fixed table (no ML needed).
        talk = SMALLTALK_EXACT.get(pp.normalize_phrase(message))
        if talk:
            if talk == "greeting" and pp.is_salam(message):
                lang = "ur"
            return ChatResult(reply=self._smalltalk_reply(talk, lang, settings), topic="smalltalk",
                              confidence=1.0, answered=True, intent_key=f"talk:{talk}",
                              context=context, lang=lang)

        # "Hello, BSCS fee?" -> greet briefly, then answer the real question.
        greeting_prefix = ""
        rest = pp.strip_greeting(message)
        if rest != message and rest:
            greeting_prefix = "Wa Alaikum Assalam! " if pp.is_salam(message) else "Hello! "
            message = rest

        self.ensure_index()
        result = self._answer(message, context, settings, lang)
        if greeting_prefix:
            result.reply = greeting_prefix + result.reply
        return result

    def _answer(self, message, context, settings, lang) -> ChatResult:
        program_ids, content = self.analyse(message)
        meaningful = [t for t in content if t not in pp.GENERIC_WORDS]
        followup = pp.is_followup(message)
        context_programs = [pid for pid in context.get("program_ids", [])
                            if pid in self.program_names]

        # Case A: only a program was named ("BSCS?", "what about BSSE?").
        if program_ids and not meaningful:
            last_topic = context.get("topic")
            topic = last_topic if last_topic in PROGRAM_TOPICS else "programs"
            return self._topic_result(topic, program_ids, 1.0, context, lang)

        if not content and not program_ids:
            return self._fallback(np.zeros(len(self.intents)), context, settings, lang)

        scores = self._score(content, program_ids)

        # Guard: if none of the meaningful words is known to the knowledge base
        # ("who won the cricket match?"), it is out of scope. Do not guess.
        if meaningful and not program_ids and not any(t in self.vocabulary for t in meaningful):
            return self._fallback(scores, context, settings, lang)

        best = int(np.argmax(scores))
        confidence = min(float(scores[best]), 1.0)   # bonuses can push a score above 1

        if confidence < self.threshold:
            # A program was clearly named but the rest is unclear:
            # describe that program rather than guessing a topic.
            if program_ids and len(meaningful) <= 1:
                return self._topic_result("programs", program_ids, confidence, context, lang)
            return self._fallback(scores, context, settings, lang)

        intent = self.intents[best]
        suggestions = self._suggestions(scores, exclude_index=best, limit=2)

        if intent.kind == "topic":
            topic = intent.topic
            if topic in SMALLTALK_TOPICS:
                return ChatResult(reply=self._smalltalk_reply(topic, lang, settings),
                                  topic="smalltalk", confidence=confidence, answered=True,
                                  intent_key=intent.key, context=context, lang=lang)
            pids = program_ids
            if not pids and topic in PROGRAM_TOPICS and followup and context_programs:
                pids = context_programs
            result = self._topic_result(topic, pids, confidence, context, lang)
            result.suggestions = suggestions
            return result

        # FAQ answer
        pids = program_ids or ([intent.program_id] if intent.program_id else [])
        if pids:
            context["program_ids"] = pids
        context["topic"] = intent.topic
        reply = intent.answer_ur if (lang == "ur" and intent.answer_ur) else intent.answer
        return ChatResult(reply=reply, topic=intent.topic, confidence=confidence,
                          answered=True, intent_key=intent.key, program_ids=pids,
                          suggestions=suggestions, context=context, lang=lang)

    def _topic_result(self, topic, program_ids, confidence, context, lang="en"):
        reply = responses.BUILDERS[topic](program_ids, lang=lang)
        if program_ids:
            context["program_ids"] = list(program_ids)
        context["topic"] = topic
        return ChatResult(reply=reply, topic=topic, confidence=confidence, answered=True,
                          intent_key=f"topic:{topic}", program_ids=list(program_ids or []),
                          context=context, lang=lang)

    def _fallback(self, scores, context, settings, lang="en"):
        suggestions = self._suggestions(scores) if len(self.intents) else []
        if not suggestions:
            suggestions = [TOPIC_EXAMPLES["fee"], TOPIC_EXAMPLES["eligibility"],
                           TOPIC_EXAMPLES["programs"]]
        if lang == "ur":
            intro = ("Maaf kijiye, mujhe is sawal ka pakka jawab maloom nahi, aur main aap ko "
                     "ghalat maloomat nahi dena chahta.\n\nShayad aap neeche diye gaye sawalon mein "
                     "se koi poochna chahte hain. Aap admission office se seedha rabta bhi kar "
                     "sakte hain:\n")
        else:
            intro = ("Sorry, I am not sure about that, and I don't want to give you wrong "
                     "information.\n\nMaybe you meant one of the suggested questions below. "
                     "You can also contact the admission office directly:\n")
        return ChatResult(reply=intro + responses.contact_block(settings, lang), topic="unknown",
                          confidence=float(scores.max()) if len(scores) else 0.0,
                          answered=False, suggestions=suggestions, context=context,
                          show_contact=True, lang=lang)
