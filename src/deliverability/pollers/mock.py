from ..classify import parse_subject_tag


class MockPoller:
    """Returns a deterministic placement based on (esp, sending_domain, mailbox)."""
    name = "mock"

    def poll(self, mailbox_address: str, recent_subjects_with_folder: list[tuple[str, str]]) -> list[dict]:
        from ..classify import classify_folder
        out = []
        for subj, folder in recent_subjects_with_folder:
            tag = parse_subject_tag(subj)
            if tag is None:
                continue
            out.append({
                "mailbox": mailbox_address,
                "placement": classify_folder(folder),
                **tag,
            })
        return out
