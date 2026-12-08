"""Help Me AI - our OWN small engine (no big AI model inside, only Python).

What it does:
  1. normalize()   cleans Arabic/English words so "المدرسة" and "مدرسة" match.
  2. TfIdf         finds the sentences in your sources closest to your question (retrieval).
  3. NaiveBayes    a small trainable model that guesses what you want (summary? quiz? question?).
  4. learned memory: answers people liked (thumbs up) are reused for the same question.
  5. cloze quiz + extractive summary: made directly from the source sentences.
Everything here is plain Python so a 2nd-prep student can read and explain it."""
import math
import random
import re
from collections import Counter

STOP = set("""و في من على الى إلى عن ان أن إن ان كان كانت هذا هذه ذلك تلك هو هي هم ما ماذا لماذا كيف متي متى اين أين الذي التي الذين او أو ثم قد لا لم لن بين كل بعد قبل مع عند هل
the a an of to in on at is are was were be been it this that these those and or for with as by from what why how when where which who do does did can i you he she we they""".split())

SEED = {  # starting examples for the intent model (it keeps learning from users)
    "summary": ["لخص", "لخصلي", "تلخيص", "اعمل ملخص", "ملخص النص", "summarize", "summary", "give me a summary", "اختصر لي الموضوع"],
    "points": ["نقاط مهمة", "اهم النقاط", "الافكار الرئيسية", "المصطلحات المهمة", "key points", "main ideas", "important terms", "list the key points"],
    "guide": ["ملخص للمذاكرة", "مذاكرة", "ورقة مراجعة", "عايز اذاكر", "study guide", "help me study", "revision sheet"],
    "quiz": ["اختبرني", "اعملي اختبار", "اسئلة", "امتحني", "quiz me", "make a quiz", "test me", "اسئلة اختيار من متعدد"],
    "greeting": ["مرحبا", "اهلا", "السلام عليكم", "ازيك", "صباح الخير", "hello", "hi", "hey", "good morning"],
    "thanks": ["شكرا", "متشكر", "تسلم", "thanks", "thank you"],
    "question": ["ما هو", "يعني ايه", "اشرح لي", "ليه", "كام", "مين", "امتى", "what is", "why", "how does", "who", "when", "explain", "عدد ايات السورة", "ما معنى"],
}


def normalize(word):
    w = re.sub(r"[\u064B-\u0652\u0640]", "", word.lower())
    w = re.sub("[إأآ]", "ا", w).replace("ى", "ي").replace("ة", "ه")
    if re.match(r"[\u0600-\u06FF]", w):
        for p in ("وال", "بال", "كال", "فال", "لل", "ال"):       # light Arabic stemming: remove "ال" prefixes
            if w.startswith(p) and len(w) - len(p) >= 3:
                w = w[len(p):]
                break
    elif len(w) > 3 and w.endswith("s") and not w.endswith(("ss", "is", "us")):
        w = w[:-1]
    return w


def tokens(text):
    return [normalize(w) for w in re.findall(r"[\w\u064B-\u0652\u0640]+", text) if normalize(w) not in STOP and len(w) > 1]


def sentences(text):
    parts = re.split(r"(?<=[.!?؟۔\n])\s+|\n+", text)
    return [p.strip() for p in parts if len(p.strip()) > 12]


class TfIdf:
    """Gives each word a weight: rare words matter more. Compares texts with cosine similarity."""
    def __init__(self, docs):
        self.docs = [Counter(tokens(d)) for d in docs]
        df = Counter(w for d in self.docs for w in d)
        n = len(docs) or 1
        self.idf = {w: math.log((n + 1) / (c + 0.5)) + 1 for w, c in df.items()}

    def vec(self, counter):
        return {w: c * self.idf.get(w, 1.0) for w, c in counter.items()}

    def cosine(self, a, b):
        dot = sum(a[w] * b.get(w, 0) for w in a)
        na = math.sqrt(sum(x * x for x in a.values())); nb = math.sqrt(sum(x * x for x in b.values()))
        return dot / (na * nb) if na and nb else 0.0

    def rank(self, query):
        q = self.vec(Counter(tokens(query)))
        return sorted(((self.cosine(q, self.vec(d)), i) for i, d in enumerate(self.docs)), reverse=True)


class NaiveBayes:
    """A tiny model that learns from examples: which words go with which intent."""
    def __init__(self):
        self.words = {}; self.count = Counter(); self.vocab = set()

    def train(self, examples):                       # examples: [(text, label)]
        for text, label in examples:
            self.count[label] += 1
            self.words.setdefault(label, Counter()).update(tokens(text) or [normalize(text)])
        self.vocab = {w for c in self.words.values() for w in c}
        return self

    def predict(self, text):
        toks = tokens(text) or [normalize(text)]
        if not any(w in self.vocab for w in toks):          # no word we know: treat as a normal question
            return "question", 0.0
        total = sum(self.count.values()); scores = {}
        for label, n in self.count.items():
            wc = self.words[label]; size = sum(wc.values())
            s = math.log(n / total)
            for w in toks:
                s += math.log((wc.get(w, 0) + 1) / (size + len(self.vocab) + 1))
            scores[label] = s
        best = max(scores, key=scores.get)
        z = sum(math.exp(v - scores[best]) for v in scores.values())
        return best, 1 / z                                   # label, confidence 0..1


def train_intent(extra=()):
    data = [(p, label) for label, phrases in SEED.items() for p in phrases]
    data += [(q, i) for q, i in extra if i in SEED]
    return NaiveBayes().train(data)


# ---------- what the engine can do ----------
def split_sources(sources):
    pieces = []
    for s in sources:
        for sent in sentences(s.get("content", "")):
            pieces.append((s.get("name", "Source"), sent))
    return pieces


def same_question(question, stored):
    """True only when the new question asks the same thing: it adds no word the stored question
    does not have. "عاصمة اليابان" is not "عاصمة فرنسا" even though most words match."""
    q = set(tokens(question)); s = set(tokens(stored))
    return bool(q) and q <= s


def answer(question, pieces, learned):
    """1) find the answer in the sources, 2) reuse a liked answer for the same question,
    3) otherwise say none and let the teacher handle it."""
    if pieces:
        idx = TfIdf([p[1] for p in pieces])
        ranked = idx.rank(question)
        top, i = ranked[0]
        if top >= 0.12:
            picked = [i] + [j for s, j in ranked[1:3] if s > top * 0.6]
            picked.sort()
            names = sorted({pieces[j][0] for j in picked})
            return " ".join(pieces[j][1] for j in picked) + "\n(" + ", ".join(names) + ")", "engine", min(1.0, top * 1.5)
    if learned:
        idx = TfIdf([e["question"] for e in learned])
        for score, i in idx.rank(question):
            if score <= 0.6:
                break
            if same_question(question, learned[i]["question"]):
                return learned[i]["answer"], "learned", score
    return None, "none", 0.0


def keywords(pieces, n=8):
    idx = TfIdf([p[1] for p in pieces])
    score = Counter()
    for d in idx.docs:
        for w, c in d.items():
            score[w] += c * idx.idf[w]
    return [w for w, _ in score.most_common(n)], idx


def summary(pieces, n=5):
    if not pieces:
        return None
    idx = TfIdf([p[1] for p in pieces])
    scores = []
    for i, d in enumerate(idx.docs):
        s = sum(c * idx.idf[w] for w, c in d.items()) / math.sqrt(sum(d.values()) or 1)
        scores.append((s, i))
    best = sorted(sorted(scores, reverse=True)[:n], key=lambda x: x[1])
    return "\n".join("• " + pieces[i][1] for _, i in best)


def key_points(pieces, n=6):
    kws, _ = keywords(pieces, n)
    lines, used = [], set()
    for k in kws:
        for _, sent in pieces:
            if k in tokens(sent) and sent not in used:
                word = next(w for w in re.findall(r"[\w\u064B-\u0652\u0640]+", sent) if normalize(w) == k)
                lines.append("• " + word + ": " + sent); used.add(sent); break
    return "\n".join(lines) if lines else None


def quiz(pieces, n=5, seed=None):
    """Fill-in-the-blank multiple choice: hide the most important word of a sentence, add 3 wrong options."""
    rnd = random.Random(seed)
    kws, idx = keywords(pieces, 40)
    surface = {}
    for _, sent in pieces:
        for w in re.findall(r"[\w\u064B-\u0652\u0640]+", sent):
            surface.setdefault(normalize(w), w)
    out = []
    cand = [p for p in pieces if 5 <= len(p[1].split()) <= 35]
    rnd.shuffle(cand)
    for _, sent in cand:
        words_in = re.findall(r"[\w\u064B-\u0652\u0640]+", sent)[1:]            # never hide the first word
        toks = [w for w in words_in if normalize(w) in kws and len(normalize(w)) >= 4]
        if not toks:
            continue
        right = max(toks, key=lambda w: idx.idf.get(normalize(w), 0))
        wrong_pool = [surface[k] for k in kws if k in surface and surface[k] != right and normalize(right) != k
                      and len(k) >= 4 and abs(len(surface[k]) - len(right)) <= 3]
        if len(wrong_pool) < 3:
            continue
        options = rnd.sample(wrong_pool, 3) + [right]
        rnd.shuffle(options)
        out.append({"q": sent.replace(right, "_____", 1), "options": options, "answer": options.index(right), "why": sent})
        if len(out) == n:
            break
    return out or None
