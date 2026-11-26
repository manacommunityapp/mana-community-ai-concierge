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

settings = Settings()
