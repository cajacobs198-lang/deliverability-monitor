class MockSender:
    name = "mock"

    def send(self, to: str, sending_domain: str, subject: str, body: str) -> dict:
        return {"esp": self.name, "to": to, "subject": subject, "sending_domain": sending_domain, "sent": True}
