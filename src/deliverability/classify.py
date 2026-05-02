FOLDER_TO_PLACEMENT = {
    "INBOX": "inbox",
    "Inbox": "inbox",
    "Junk Email": "spam",
    "Spam": "spam",
    "[Gmail]/Spam": "spam",
    "Promotions": "promotions",
    "CATEGORY_PROMOTIONS": "promotions",
}


def classify_folder(folder: str) -> str:
    return FOLDER_TO_PLACEMENT.get(folder, "other")


def build_subject_tag(run_id: str, esp: str, sending_domain: str, mailbox: str) -> str:
    return f"[DM-{run_id}-{esp}-{sending_domain}-{mailbox}]"


def parse_subject_tag(subject: str) -> dict | None:
    if not subject.startswith("[DM-"):
        return None
    inner = subject[1:].split("]", 1)[0]  # 'DM-...'
    parts = inner.split("-", 4)
    if len(parts) < 5:
        return None
    _, run_id, esp, sending_domain, mailbox = parts
    return {"run_id": run_id, "esp": esp, "sending_domain": sending_domain, "mailbox": mailbox}
