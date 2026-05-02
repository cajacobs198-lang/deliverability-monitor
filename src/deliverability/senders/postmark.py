import httpx


class PostmarkSender:
    name = "postmark"

    def __init__(self, server_token: str):
        self.server_token = server_token

    def send(self, to: str, sending_domain: str, subject: str, body: str) -> dict:
        if not self.server_token:
            return {"esp": self.name, "sent": False, "reason": "no token"}
        with httpx.Client(timeout=10.0) as c:
            r = c.post(
                "https://api.postmarkapp.com/email",
                headers={
                    "X-Postmark-Server-Token": self.server_token,
                    "Accept": "application/json",
                },
                json={
                    "From": f"deliverability@{sending_domain}",
                    "To": to,
                    "Subject": subject,
                    "TextBody": body,
                },
            )
            r.raise_for_status()
            return {"esp": self.name, "sent": True}
