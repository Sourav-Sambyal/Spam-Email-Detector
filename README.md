# Spam Email Detector

A Streamlit-based academic project that classifies email messages as **spam** or **ham (likely legitimate)** using TF-IDF features and Multinomial Naive Bayes.

The application accepts pasted email content and `.eml` file uploads.

## Features

- Paste email subject and body for classification.
- Upload `.eml` files for email parsing and classification.
- Extract sender, subject and readable message content.
- Display spam probability and textual indicators.
- Provide a simple Streamlit interface.

## Important Limitations

- This is an academic prototype, not a production email-security product.
- A ham prediction does not prove that an email is safe.
- A spam prediction is not proof of fraud.
- The application does not authenticate senders, verify link destinations, scan attachments or validate email claims.
- Textual indicators are transparent heuristics, separate from the machine-learning model.
- Do not upload confidential or personal emails to a hosted instance.

## Dataset

The project uses the Apache SpamAssassin Public Mail Corpus.

Dataset source:

https://spamassassin.apache.org/old/publiccorpus/

Selected archives:

- `20030228_easy_ham`
- `20030228_hard_ham`
- `20030228_spam`
- `20030228_spam_2`

The training script downloads and parses the original email archives, ignores attachments and creates a labelled dataset.

The corpus is historical. Performance on modern spam and phishing emails may differ.

## Model

The classification pipeline uses:

- TF-IDF word-level vectorization.
- Unigrams and bigrams.
- Multinomial Naive Bayes.
- Alpha smoothing: 0.5.
- Stratified 80/20 train-test split.
- Random state: 42.

## Evaluation Results

The completed evaluation produced the following results:

| Metric | Result |
|---|---:|
| Total emails | 4,513 |
| Training samples | 3,610 |
| Testing samples | 903 |
| Accuracy | 97.67% |
| Spam precision | 99.13% |
| Spam recall | 94.97% |
| Spam F1-score | 97.00% |

### Confusion Matrix

| Actual / Predicted | Ham | Spam |
|---|---:|---:|
| Ham | 542 | 3 |
| Spam | 18 | 340 |

These results come from one stratified test split. They do not establish performance on independent or modern email datasets.

Detailed metrics are available in `reports/evaluation.json`.

## Windows Setup (PowerShell)

Use Python 3.13.

```powershell
cd D:\PROJECTS\Spam-Email-Detector

& "D:\COMPILERS\PYTHON 3.13.17\python.exe" -m venv .venv313

.\.venv313\Scripts\Activate.ps1

python -m pip install --upgrade pip

python -m pip install -r requirements.txt

python -m src.train_model

python -m pytest -v

streamlit run app.py
```

The first training run requires an internet connection to download the dataset.

Training generates:

- `data/processed/emails.csv`
- `models/spam_model.joblib`
- `reports/evaluation.json`

## Input Formats

### Paste Email

Paste the email subject and body into the application.

### Upload `.eml`

The parser extracts:

- From
- Subject
- Readable text/plain content
- HTML text as a fallback when plain text is unavailable

Attachments are ignored and never executed.

The sender field is displayed for context and is not proof of identity.

## Project Structure

```text
Spam-Email-Detector/
|-- .streamlit/
|-- data/
|   |-- raw/
|   `-- processed/
|-- models/
|-- reports/
|-- scripts/
|-- src/
|-- tests/
|-- app.py
|-- requirements.txt
|-- README.md
`-- .gitignore
```

Dataset files and trained model artifacts are excluded from Git.

## Deployment

The application can be deployed on a Python-compatible hosting platform that supports Streamlit.

Because the trained model and dataset files are excluded from Git, deployment must provide the model artifact through a controlled build or artifact-delivery process.

Do not commit private emails, credentials or environment secrets.

## Academic Disclaimer

This project demonstrates email parsing, text preprocessing, feature extraction, machine-learning classification and application deployment concepts. It is intended for educational and demonstration purposes only.
## Live Demo

**Try the deployed application:**  
https://spam-email-detector-sourav.streamlit.app/

## Project Status

- Model training: Completed
- Model evaluation: Completed
- Streamlit interface: Completed
- GitHub repository: Published
- Streamlit deployment: Successful
- Live spam and legitimate email tests: Passed
