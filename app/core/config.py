from pydantic_settings import BaseSettings

class Settings(BaseSettings):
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

    class Config:
        env_file = ".env"

# Instância única (global)
settings = Settings()
