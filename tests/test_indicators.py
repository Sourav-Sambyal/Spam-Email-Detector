from src.indicators import inspect_text


def test_link_indicator():
    assert any("web-link" in item for item in inspect_text("Visit https://example.com"))


def test_no_false_security_claim():
    assert inspect_text("Hello, see you tomorrow.") == []
