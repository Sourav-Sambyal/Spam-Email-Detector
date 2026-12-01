"""Transparent heuristic indicators; these are not proof of maliciousness."""
import re

URL_RE = re.compile(r"https?://|www\.", re.I)
URGENT = ("urgent", "immediately", "act now", "limited time", "expires today", "suspended")
CREDENTIALS = ("password", "one-time password", "otp", "login details", "verify your account", "bank details")
REWARD = ("you have won", "winner", "claim your prize", "gift card", "lottery")


def inspect_text(text: str) -> list[str]:
    lower = text.lower()
    flags = []
    links = len(URL_RE.findall(text))
    if links:
        flags.append(f"Contains {links} web-link indicator(s). Check destinations carefully.")
    if any(term in lower for term in URGENT):
        flags.append("Contains urgency or account-pressure wording.")
    if any(term in lower for term in CREDENTIALS):
        flags.append("Mentions credentials, account verification, or sensitive information.")
    if any(term in lower for term in REWARD):
        flags.append("Contains prize, reward, or lottery wording.")
    return flags
