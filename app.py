"""
NLP Box - analisis sentimen alasan klik video YouTube (Flask)
Lexicon dibaca dari data/lexicon.json (hasil salinan sheet Lexicon di Excel).
Mau tambah kata? Edit file itu, simpan, lalu restart server.
"""
import json
import re
from pathlib import Path

from flask import Flask, jsonify, render_template, request

import decision_tree as dt

BASE = Path(__file__).parent
app = Flask(__name__)

LEX = json.loads((BASE / "data" / "lexicon.json").read_text(encoding="utf-8"))
POSITIVE, NEGATIVE = LEX["positive"], LEX["negative"]
STOP = set(LEX["stopwords"])
NEGATION = {"not", "no", "never", "dont", "tidak", "bukan", "gak", "nggak", "ga", "tak"}


def analyze(text: str) -> dict:
    # 1) clean: huruf kecil + buang tanda baca
    clean = " ".join(re.sub(r"[^a-z0-9 ]", " ", text.lower()).split())
    tokens = clean.split()
    padded = f" {clean} "

    # 2) cocokkan lexicon (kata utuh atau frasa, sama seperti rumus SEARCH di Excel)
    pos_hits = [w for w in POSITIVE if f" {w} " in padded]
    neg_hits = [w for w in NEGATIVE if f" {w} " in padded]

    # 3) tandai tiap token
    kind = ["plain"] * len(tokens)
    for i, w in enumerate(tokens):
        if w in STOP:
            kind[i] = "stop"
    for hits, k in ((pos_hits, "pos"), (neg_hits, "neg")):
        for phrase in hits:
            p = phrase.split()
            for i in range(len(tokens) - len(p) + 1):
                if tokens[i:i + len(p)] == p:
                    for j in range(i, i + len(p)):
                        kind[j] = k

    # 4) label
    pos, neg = len(pos_hits), len(neg_hits)
    label = "Positive" if pos > neg else "Negative" if neg > pos else "Neutral"

    notes = []
    if NEGATION & set(tokens):
        notes.append("Ada kata negasi (not, tidak, dont, ...). Lexicon membaca kata satu per satu, "
                     "jadi “not boring” tetap dihitung Negative.")
    if pos == 0 and neg == 0:
        notes.append("Belum ada kata yang cocok dengan lexicon, jadi hasilnya Neutral. "
                     "Coba pakai kata seperti interesting, boring, atau menarik.")

    return {
        "original": text,
        "clean": clean,
        "tokens": [{"word": w, "kind": k} for w, k in zip(tokens, kind)],
        "keywords": [w for w in tokens if w not in STOP],
        "pos_hits": pos_hits, "neg_hits": neg_hits,
        "pos": pos, "neg": neg, "sentiment": label, "notes": notes,
    }


@app.route("/")
def index():
    return render_template("index.html", options=dt.OPTIONS, labels=dt.LABELS,
                           rules=dt.all_rules())


@app.post("/api/analyze")
def api_analyze():
    text = (request.get_json(silent=True) or {}).get("text", "").strip()
    if not text:
        return jsonify(error="Ketik alasanmu dulu, lalu tekan Analisis."), 400
    return jsonify(analyze(text[:500]))


@app.post("/api/predict")
def api_predict():
    body = request.get_json(silent=True) or {}
    data = {k: body.get(k) for k in dt.OPTIONS}
    if any(data[k] not in values for k, values in dt.OPTIONS.items()):
        return jsonify(error="Pilih keempat atribut dulu."), 400
    return jsonify(dt.predict(data))


if __name__ == "__main__":
    app.run(debug=True)
