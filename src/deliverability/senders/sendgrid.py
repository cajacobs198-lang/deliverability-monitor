import httpx


class SendGridSender:
    name = "sendgrid"

    def __init__(self, api_key: str):
        self.api_key = api_key

    def send(self, to: str, sending_domain: str, subject: str, body: str) -> dict:
        if not self.api_key:
            return {"esp": self.name, "sent": False, "reason": "no api key"}
        with httpx.Client(timeout=10.0) as c:
            r = c.post(
                "https://api.sendgrid.com/v3/mail/send",
                headers={"Authorization": f"Bearer {self.api_key}"},
                json={
                    "personalizations": [{"to": [{"email": to}]}],
                    "from": {"email": f"deliverability@{sending_domain}"},
                    "subject": subject,
                    "content": [{"type": "text/plain", "value": body}],
                },
            )
            r.raise_for_status()
            return {"esp": self.name, "sent": True, "status": r.status_code}
