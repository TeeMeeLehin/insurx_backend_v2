from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    SUPABASE_URL: str
    SUPABASE_KEY: str
    JWT_SECRET: str
    JWT_EXPIRES_IN: str = "30d"
    GEMINI_API_KEY: str
    OPENAI_API_KEY: str | None = None
    WEATHERSTACK_API_KEY: str
    STRIPE_SECRET_KEY: str | None = None
    PAYSTACK_SECRET_KEY: str | None = None
    PORT: int = 5000

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()
