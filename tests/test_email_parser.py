from src.email_parser import parse_eml_bytes


def test_parse_simple_eml():
    raw = (b"From: sender@example.com\r\nSubject: Test message\r\n"
           b"MIME-Version: 1.0\r\nContent-Type: text/plain; charset=utf-8\r\n\r\n"
           b"Hello, this is a normal message.")
    result = parse_eml_bytes(raw)
    assert result["sender"] == "sender@example.com"
    assert result["subject"] == "Test message"
    assert "normal message" in result["body"]


def test_attachment_is_not_in_body():
    raw = (b"From: sender@example.com\r\nSubject: File\r\nMIME-Version: 1.0\r\n"
           b"Content-Type: multipart/mixed; boundary=x\r\n\r\n--x\r\n"
           b"Content-Type: text/plain\r\n\r\nRead this.\r\n--x\r\n"
           b"Content-Type: application/octet-stream\r\nContent-Disposition: attachment; filename=evil.txt\r\n\r\n"
           b"do not read\r\n--x--\r\n")
    result = parse_eml_bytes(raw)
    assert "Read this" in result["body"]
    assert "do not read" not in result["body"]
