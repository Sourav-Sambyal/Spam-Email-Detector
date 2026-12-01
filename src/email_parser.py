
"""Safe extraction of readable text from RFC 822 .eml files."""

from email import policy
from email.parser import BytesParser
from html.parser import HTMLParser
from pathlib import Path


class _HTMLText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self._skip = 0

    def handle_starttag(self, tag, attrs):
        if tag.lower() in {"script", "style"}:
            self._skip += 1

    def handle_endtag(self, tag):
        if tag.lower() in {"script", "style"} and self._skip:
            self._skip -= 1

    def handle_data(self, data):
        if not self._skip:
            self.parts.append(data)


def _html_to_text(value: str) -> str:
    parser = _HTMLText()
    try:
        parser.feed(value)
        return " ".join(parser.parts)
    except Exception:
        return value


def _extract_body(message) -> str:
    plain_parts, html_parts = [], []
    parts = message.walk() if message.is_multipart() else [message]

    for part in parts:
        if part.get_content_disposition() == "attachment":
            continue

        content_type = part.get_content_type()
        if content_type not in {"text/plain", "text/html"}:
            continue

        try:
            content = part.get_content()
        except (LookupError, UnicodeDecodeError, AttributeError):
            payload = part.get_payload(decode=True) or b""
            charset = part.get_content_charset() or "utf-8"
            content = payload.decode(charset, errors="replace")

        if not isinstance(content, str):
            continue

        if content_type == "text/plain":
            plain_parts.append(content)
        else:
            html_parts.append(_html_to_text(content))

    selected = plain_parts if plain_parts else html_parts
    return "\n".join(selected).replace("\ufeff", "").strip()


def parse_eml_bytes(raw: bytes) -> dict:
    # Remove an optional UTF-8 BOM before parsing message headers.
    raw = raw.removeprefix(b"\xef\xbb\xbf")

    message = BytesParser(policy=policy.default).parsebytes(raw)

    sender = str(message.get("From", ""))
    subject = str(message.get("Subject", ""))

    body = _extract_body(message)

    # Remove any BOM that may remain in decoded text.
    sender = sender.replace("\ufeff", "").strip()
    subject = subject.replace("\ufeff", "").strip()
    body = body.replace("\ufeff", "").strip()

    return {
        "sender": sender,
        "subject": subject,
        "body": body,
        "text": f"Subject: {subject}\n\n{body}".strip()
    }


def parse_eml_file(path: str | Path) -> dict:
    return parse_eml_bytes(Path(path).read_bytes())
