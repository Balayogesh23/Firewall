import re
import urllib.parse


def load_payloads(file_path, label):
    data = []

    with open(file_path, "r") as f:
        for line in f:
            line = line.strip()
            if line:
                data.append((line, label))

    return data


def load_all_data():
    dataset = []

    dataset += load_payloads("data/attacks/crlf.txt", 1)
    dataset += load_payloads("data/attacks/sqli.txt", 1)
    dataset += load_payloads("data/attacks/xss.txt", 1)

    dataset += load_payloads("data/normal/normal.txt", 0)

    return dataset


def normalize(text: str) -> str:
    if not text:
        return ""

    for _ in range(3):
        text = urllib.parse.unquote(text)

    text = text.lower()

    text = re.sub(r"%u0*([0-9a-fA-F]{2})", lambda m: chr(int(m.group(1), 16)), text)

    return text
