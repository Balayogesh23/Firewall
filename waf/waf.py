from typing import Tuple, List
import re
import urllib.parse
import joblib
from flask import Flask, request, abort

from rule_engine import evaluate_rules

app = Flask(__name__)

model = joblib.load("waf_model.pkl")
vectorizer = joblib.load("vectorizer.pkl")

def normalize(text: str) -> str:
    if not text:
        return ""

    for _ in range(3):
        text = urllib.parse.unquote(text)

    text = text.lower()

    text = re.sub(r"%u0*([0-9a-fA-F]{2})", lambda m: chr(int(m.group(1), 16)), text)

    return text


def explain_prediction(payload: str):
    features = vectorizer.transform([payload])
    feature_names = vectorizer.get_feature_names_out()

    indices = features.nonzero()[1]
    active_features = [feature_names[i] for i in indices]

    return active_features[:10]

def ml_score(payload: str) -> Tuple[int, List[str]]:
    features = vectorizer.transform([payload])
    prediction = model.predict(features)[0]

    reasons = explain_prediction(payload)

    score = 5 if prediction == 1 else 0

    return score, reasons

def collect_request_data():
    parts = []

    parts.append(request.path)
    parts.append(request.query_string.decode(errors="ignore"))
    parts.append(request.get_data(as_text=True) or "")

    for k, v in request.headers.items():
        parts.append(f"{k}:{v}")
    for c in request.cookies:
        parts.append(c)

    return " ".join(parts)

@app.before_request
def waf():
    raw_payload = collect_request_data()
    payload = normalize(raw_payload)

    rule_score, rule_reasons = evaluate_rules(payload, raw_payload)
    ml_based_score, ml_reasons = ml_score(payload)

    total_score = rule_score + ml_based_score

    all_reasons = rule_reasons + ml_reasons

    if total_score >= 8:
        print("\n🚫 [BLOCKED REQUEST]")
        print(f"Score: {total_score}")
        print(f"Reasons: {all_reasons}")
        print(f"Payload: {payload}")

        abort(403, description="Request blocked due to security policy")

    elif total_score > 0:
        print("\n⚠️ [SUSPICIOUS]")
        print(f"Score: {total_score}")
        print(f"Reasons: {all_reasons}")

    else:
        print("\n✅ [OK]")

@app.route("/")
def home():
    return "Safe Request ✅"


@app.route("/login", methods=["POST"])
def login():
    return "Login Success"


@app.route("/test", methods=["GET", "POST"])
def test():
    return "Test Passed ✅"


if __name__ == "__main__":
    app.run(debug=True)
