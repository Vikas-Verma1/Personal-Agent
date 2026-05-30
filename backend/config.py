from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    COHERE_API_KEY: str
    DATABASE_URL: str
    GOOGLE_CLIENT_ID: str
    GOOGLE_CLIENT_SECRET: str
    GOOGLE_REDIRECT_URI: str
    NOTION_INTEGRATION_TOKEN: str
    NOTION_DATABASE_ID: str

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()