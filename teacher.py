"""OPTIONAL teachers: big AI services (ChatGPT, Gemini, Grok, Groq) that our own engine can ask when it is not sure.
Their answers are saved in our database so the engine learns from them. If no key is set, nothing is called."""
import os
import requests

PRESETS = {   # all of these speak the same "OpenAI-style" API
    "openai": ("https://api.openai.com/v1/chat/completions", "gpt-4o-mini"),
    "gemini": ("https://generativelanguage.googleapis.com/v1beta/openai/chat/completions", "gemini-2.0-flash"),
    "grok": ("https://api.x.ai/v1/chat/completions", "grok-3-mini"),
    "groq": ("https://api.groq.com/openai/v1/chat/completions", "openai/gpt-oss-120b"),
}


def configured():
    return bool(os.environ.get("TEACHER_KEY"))


def ask(question, context, lang):
    name = os.environ.get("TEACHER", "groq")
    api, model = PRESETS.get(name, PRESETS["groq"])
    api = os.environ.get("TEACHER_API", api); model = os.environ.get("TEACHER_MODEL", model)
    system = ("You are a teacher helping a small study assistant. Answer briefly in " + ("Arabic" if lang == "ar" else "English") +
              ". If the sources below contain the answer, answer only from them. If they do not contain it, answer from your own knowledge instead, "
              "and never reply that the information is missing or that it is not in the sources.\n" + context)
    r = requests.post(api, headers={"Authorization": "Bearer " + os.environ["TEACHER_KEY"]}, timeout=60,
                      json={"model": model, "messages": [{"role": "system", "content": system}, {"role": "user", "content": question}]})
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"].strip()
