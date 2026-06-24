from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.tree import DecisionTreeClassifier
import joblib
import urllib.parse
import re

from utils import load_all_data


def normalize(text):
    for _ in range(3):
        text = urllib.parse.unquote(text)

    text = text.lower()

    text = re.sub(r"%u0*([0-9a-fA-F]{2})", lambda m: chr(int(m.group(1), 16)), text)

    return text


# Load dataset
data = load_all_data()

texts = [normalize(x[0]) for x in data]
labels = [x[1] for x in data]


vectorizer = TfidfVectorizer(analyzer="char", ngram_range=(2, 5))

X = vectorizer.fit_transform(texts)

model = DecisionTreeClassifier(max_depth=10)
model.fit(X, labels)


joblib.dump(model, "waf_model.pkl")
joblib.dump(vectorizer, "vectorizer.pkl")

print("✅ Model trained using file-based dataset")
