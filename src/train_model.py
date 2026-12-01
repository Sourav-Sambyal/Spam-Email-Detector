"""Download, parse, train and evaluate the SpamAssassin email classifier."""

import argparse
import csv
import json
import tarfile
import urllib.request
from pathlib import Path
from email import policy
from email.parser import BytesParser
from html import unescape
import re

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, confusion_matrix, classification_report
)
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
MODELS = ROOT / "models"
REPORTS = ROOT / "reports"

BASE = "https://spamassassin.apache.org/old/publiccorpus/"

ARCHIVES = {
    "20030228_easy_ham.tar.bz2": "ham",
    "20030228_hard_ham.tar.bz2": "ham",
    "20030228_spam.tar.bz2": "spam",
    "20030228_spam_2.tar.bz2": "spam",
}


def download_archives():
    RAW.mkdir(parents=True, exist_ok=True)

    for filename in ARCHIVES:
        destination = RAW / filename

        if destination.exists() and destination.stat().st_size > 0:
            print(f"Using cached archive: {filename}")
            continue

        print(f"Downloading {filename} ...")
        urllib.request.urlretrieve(BASE + filename, destination)

        if destination.stat().st_size == 0:
            raise RuntimeError(f"Downloaded archive is empty: {filename}")


def extract_text(message):
    plain_parts = []
    html_parts = []

    parts = message.walk() if message.is_multipart() else [message]

    for part in parts:
        if part.get_content_disposition() == "attachment":
            continue

        content_type = part.get_content_type()

        if content_type not in {"text/plain", "text/html"}:
            continue

        try:
            body = part.get_content()
        except Exception:
            payload = part.get_payload(decode=True) or b""
            charset = part.get_content_charset() or "utf-8"
            body = payload.decode(charset, errors="replace")

        if not isinstance(body, str):
            continue

        if content_type == "text/plain":
            plain_parts.append(body)
        else:
            body = re.sub(r"<(script|style)\b[^>]*>.*?</\1>", " ",
                          body, flags=re.I | re.S)
            html_parts.append(unescape(re.sub(r"<[^>]+>", " ", body)))

    subject = str(message.get("Subject", ""))
    body = " ".join(plain_parts if plain_parts else html_parts)

    return f"Subject: {subject}\n\n{body}".strip()


def load_corpus():
    records = []
    seen = set()

    for archive, label in ARCHIVES.items():
        path = RAW / archive

        if not path.exists():
            raise FileNotFoundError(f"Missing archive: {path}")

        print(f"Reading {archive} ...")

        with tarfile.open(path, mode="r:bz2") as tar:
            for member in tar.getmembers():
                if not member.isfile() or member.size > 2_000_000:
                    continue

                fileobj = tar.extractfile(member)

                if fileobj is None:
                    continue

                try:
                    message = BytesParser(
                        policy=policy.default
                    ).parsebytes(fileobj.read())

                    text = extract_text(message)
                except Exception:
                    continue

                if len(text.strip()) < 20 or text in seen:
                    continue

                seen.add(text)
                records.append({
                    "text": text,
                    "label": label,
                    "source_archive": archive
                })

    if not records or {r["label"] for r in records} != {"ham", "spam"}:
        raise RuntimeError(
            "Corpus loading failed: both ham and spam emails are required."
        )

    return records


def save_dataset(records):
    PROCESSED.mkdir(parents=True, exist_ok=True)
    output = PROCESSED / "emails.csv"

    with output.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=["text", "label"])
        writer.writeheader()

        for record in records:
            writer.writerow({
                "text": record["text"],
                "label": record["label"]
            })

    print(f"Saved {len(records)} unique emails to {output}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--skip-download", action="store_true")
    args = parser.parse_args()

    if not args.skip_download:
        download_archives()

    records = load_corpus()
    save_dataset(records)

    texts = [r["text"] for r in records]
    labels = [r["label"] for r in records]

    X_train, X_test, y_train, y_test = train_test_split(
        texts,
        labels,
        test_size=0.2,
        random_state=42,
        stratify=labels
    )

    print(f"Training emails: {len(X_train)}")
    print(f"Testing emails: {len(X_test)}")

    model = Pipeline([
        ("tfidf", TfidfVectorizer(
            lowercase=True,
            strip_accents="unicode",
            ngram_range=(1, 2),
            min_df=2,
            max_features=150000,
            sublinear_tf=True,
            stop_words="english"
        )),
        ("classifier", MultinomialNB(alpha=0.5))
    ])

    print("Training model ...")
    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    metrics = {
        "dataset_rows": len(records),
        "class_counts": {
            label: labels.count(label) for label in ("ham", "spam")
        },
        "train_rows": len(X_train),
        "test_rows": len(X_test),
        "accuracy": float(accuracy_score(y_test, predictions)),
        "precision_spam": float(precision_score(
            y_test, predictions, pos_label="spam", zero_division=0
        )),
        "recall_spam": float(recall_score(
            y_test, predictions, pos_label="spam", zero_division=0
        )),
        "f1_spam": float(f1_score(
            y_test, predictions, pos_label="spam", zero_division=0
        )),
        "confusion_matrix_labels": ["ham", "spam"],
        "confusion_matrix": confusion_matrix(
            y_test, predictions, labels=["ham", "spam"]
        ).tolist(),
        "classification_report": classification_report(
            y_test, predictions, zero_division=0, output_dict=True
        ),
        "dataset_source": "Apache SpamAssassin Public Mail Corpus",
        "split": "stratified 80/20; random_state=42",
        "model": "TF-IDF + Multinomial Naive Bayes"
    }

    MODELS.mkdir(parents=True, exist_ok=True)
    REPORTS.mkdir(parents=True, exist_ok=True)

    joblib.dump(model, MODELS / "spam_model.joblib")

    (REPORTS / "evaluation.json").write_text(
        json.dumps(metrics, indent=2),
        encoding="utf-8"
    )

    print("\nFINAL EVALUATION")
    print(json.dumps({
        key: value for key, value in metrics.items()
        if key != "classification_report"
    }, indent=2))

    print("\nModel and evaluation report saved successfully.")


if __name__ == "__main__":
    main()
