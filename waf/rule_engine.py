import re

def evaluate_rules(payload: str, raw_payload: str):
    score = 0
    reasons = []

    if "\r" in payload or "\n" in payload:
        score += 10
        reasons.append("CRLF detected")

    if "%0d" in raw_payload.lower() or "%0a" in raw_payload.lower():
        score += 5
        reasons.append("Encoded CRLF attempt")

    if "set-cookie:" in payload and ("\r" in payload or "\n" in payload):
        score += 10
        reasons.append("Header Injection")

    if "<script" in payload:
        score += 5
        reasons.append("XSS")

    if "union select" in payload:
        score += 5
        reasons.append("SQLi")

    return score, reasons