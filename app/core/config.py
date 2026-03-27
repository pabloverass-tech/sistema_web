"""Configurações globais da aplicação.

Usa BaseSettings para ler variáveis de ambiente automaticamente.
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    
    """Modelo central de configuração da API."""

    # Lê valores de `.env` quando existir.
    model_config = SettingsConfigDict(env_file='.env', env_file_encoding='utf-8', extra='ignore')

    app_name: str = 'Destack Autoescola API'
    
    # Banco
    database_url: str

    # JWT
    jwt_secret: str
    jwt_algorithm: str
    access_token_exp_minutes: int

    # Sistema
    auto_create_schema: bool
    password_hash_scheme: str

    # Frontend
    frontend_app_url: str

    # Google OAuth
    google_client_id: str
    google_client_secret: str
    google_redirect_uri: str
    google_allowed_emails: str  # pode melhorar depois

    # CORS
    cors_allow_origins: str  # vamos tratar depois

    model_config = SettingsConfigDict(
        env_file=".env"
    )

@lru_cache
def get_settings() -> Settings:
    """Retorna configuração em cache para evitar recriação a cada request."""
    return Settings()

