from deliverability.classify import build_subject_tag, parse_subject_tag, classify_folder


def test_tag_round_trip():
    tag = build_subject_tag("r1", "sendgrid", "mail_acme_com", "seed1")
    parsed = parse_subject_tag(tag + " something")
    assert parsed == {"run_id": "r1", "esp": "sendgrid", "sending_domain": "mail_acme_com", "mailbox": "seed1"}


def test_unrelated_subject_returns_none():
    assert parse_subject_tag("hello") is None


def test_folder_classification():
    assert classify_folder("INBOX") == "inbox"
    assert classify_folder("[Gmail]/Spam") == "spam"
    assert classify_folder("Promotions") == "promotions"
    assert classify_folder("Random") == "other"
