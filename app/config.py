from pydantic import ConfigDict
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    model_config = ConfigDict(env_file=".env", extra="ignore")

    app_name: str = "mana-community-ai-concierge"
    environment: str = "development"
    debug: bool = False
    port: int = 8090
    host: str = "0.0.0.0"

    services_platform_url: str = "http://localhost:8084"
    core_service_url: str = "http://localhost:8080"
    finance_service_url: str = "http://localhost:8083"

    llm_provider: str = "rule_rag_hybrid"
    service_auth_secret: str = ""
    allowed_origins: str = "http://localhost:3000,http://localhost:5173"
    gateway_base_url: str = "http://localhost:8080"
    live_upstream: bool = False

    @property
    def allowed_origins_list(self) -> list[str]:
        return [o.strip() for o in self.allowed_origins.split(",") if o.strip()]

settings = Settings()
