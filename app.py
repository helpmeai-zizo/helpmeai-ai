"""Help Me AI - Python service (Flask). The PHP website sends the user's question, sources and learned examples.
Our own engine (engine.py) answers. A big AI "teacher" (teacher.py) is optional and only used when the engine is not sure."""
import os

import requests

from flask import Flask, jsonify, request

import engine
import teacher

app = Flask(__name__)
SECRET = os.environ.get("AI_SECRET", "CHANGE_ME_LONG_RANDOM_TEXT")   # same value as AI_SECRET in config.php

GREET = {"ar": "أهلاً! ضيف مصادرك واسألني عنها، أو اطلب تلخيص أو اختبار.", "en": "Hi! Add your sources and ask about them, or ask for a summary or quiz."}
THANKS = {"ar": "العفو! 😊", "en": "You're welcome!"}
NOSRC = {"ar": "ضيف مصدر الأول.", "en": "Add a source first."}
UNSURE = {"ar": "مش لاقي الإجابة دي في المصادر.", "en": "I cannot find that in the sources."}


def java_stats(sources):
    """Optional: ask the small Java service (TextStats.java) for word count and reading time. Skipped if it is not running."""
    try:
        text = "\n".join(s.get("content", "") for s in sources)
        r = requests.post(os.environ.get("JAVA_URL", "http://127.0.0.1:8081") + "/stats", data=text.encode("utf-8"), timeout=2)
        j = r.json()
        return f"{j['words']} words, {j['sentences']} sentences, about {j['readMinutes']} min"
    except Exception:
        return None


@app.get("/")
def home():
    return jsonify(ok=True, service="help-me-ai", teacher=teacher.configured())


@app.post("/ask")
def ask():
    if request.headers.get("X-Secret") != SECRET:
        return jsonify(error="forbidden"), 403
    d = request.get_json(force=True)
    lang = "en" if d.get("lang") == "en" else "ar"
    question = (d.get("question") or "").strip()
    task = d.get("task", "chat")
    learned = d.get("examples", [])
    pieces = engine.split_sources(d.get("sources", []))

    # 1) What does the user want? A button gives it directly, free text goes to our trained model.
    intent, conf = task, 1.0
    if task == "chat":
        model = engine.train_intent([(e["question"], e.get("intent", "")) for e in learned])
        intent, conf = model.predict(question)

    # 2) Do it with our own engine.
    source, quiz = "engine", None
    if intent == "greeting":
        text, source = GREET[lang], "engine"
    elif intent == "thanks":
        text, source = THANKS[lang], "engine"
    elif intent in ("summary", "points", "guide", "quiz"):
        if not pieces:
            text, source = NOSRC[lang], "engine"
        elif intent == "summary":
            text = engine.summary(pieces)
        elif intent == "points":
            text = engine.key_points(pieces)
        elif intent == "guide":
            text = (engine.summary(pieces, 3) or "") + "\n\n" + (engine.key_points(pieces, 4) or "")
        else:
            quiz = engine.quiz(pieces)
            text = "Quiz" if quiz else None
        text = text or UNSURE[lang]
        if intent == "summary" and (stats := java_stats(d.get("sources", []))):
            text += "\n\n[" + stats + " - Java]"
    else:
        text, source, conf = engine.answer(question, pieces, learned)
        if text is None:
            # 3) Not sure: ask the optional teacher, if one is configured.
            if teacher.configured():
                ctx = "\n".join(p[1] for p in pieces[:40])[:8000]
                try:
                    text, source = teacher.ask(question, ctx, lang), "teacher"
                except Exception:
                    text, source = UNSURE[lang], "engine"
            else:
                text, source = UNSURE[lang], "engine"
    return jsonify(answer=text, quiz=quiz, source=source, intent=intent, confidence=round(conf, 2))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
