import uuid
from datetime import datetime
from .config import settings
from .senders import MockSender, SendGridSender, PostmarkSender
from .pollers import MockPoller
from .classify import build_subject_tag
from .models import session_factory, Run, SeedSend, Placement

MAILBOXES = [
    {"provider": "gmail", "address": "seed.gmail@example.com"},
    {"provider": "outlook", "address": "seed.outlook@example.com"},
]


def _senders():
    if settings().dm_mode == "mock":
        return [MockSender()]
    return [
        SendGridSender(settings().sendgrid_api_key),
        PostmarkSender(settings().postmark_server_token),
    ]


def execute_run() -> str:
    run_id = uuid.uuid4().hex[:10]
    Session = session_factory()
    senders = _senders()
    poller = MockPoller()
    with Session() as s:
        s.add(Run(id=run_id, started_at=datetime.utcnow()))
        sent_subjects: list[tuple[str, str, str, str, str]] = []
        for sender in senders:
            for sending_domain in settings().domain_list:
                for mb in MAILBOXES:
                    tag = build_subject_tag(run_id, sender.name, sending_domain.replace(".", "_"), mb["address"].split("@")[0])
                    subject = f"{tag} deliverability test"
                    sender.send(mb["address"], sending_domain, subject, "test")
                    s.add(SeedSend(
                        run_id=run_id, esp=sender.name, sending_domain=sending_domain,
                        mailbox=mb["address"], subject_tag=tag,
                    ))
                    # In real impl we'd defer this poll. For mock mode, place immediately.
                    sent_subjects.append((subject, "INBOX", sender.name, sending_domain, mb["address"]))
        s.commit()
        # Poll: in mock mode treat all as inbox.
        for subj, folder, esp, sd, mb in sent_subjects:
            placements = poller.poll(mb, [(subj, folder)])
            for p in placements:
                s.add(Placement(
                    run_id=run_id, esp=p["esp"], sending_domain=sd,
                    mailbox=p["mailbox"], placement=p["placement"],
                ))
        s.commit()
    return run_id


def summarize_run(run_id: str) -> dict:
    Session = session_factory()
    with Session() as s:
        rows = s.query(Placement).filter_by(run_id=run_id).all()
    by_esp: dict[str, dict[str, int]] = {}
    for r in rows:
        d = by_esp.setdefault(r.esp, {"inbox": 0, "spam": 0, "promotions": 0, "missing": 0, "other": 0})
        d[r.placement] = d.get(r.placement, 0) + 1
    return {"run_id": run_id, "by_esp": by_esp}
