from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    dm_mode: str = "mock"
    database_url: str = "sqlite:///./dm.db"
    sendgrid_api_key: str = ""
    postmark_server_token: str = ""
    sending_domains: str = "mail.example.com"
    alert_drop_pct: float = 15.0
    slack_webhook_url: str = ""

    @property
    def domain_list(self) -> list[str]:
        return [d.strip() for d in self.sending_domains.split(",") if d.strip()]


def settings() -> Settings:
    return Settings()
