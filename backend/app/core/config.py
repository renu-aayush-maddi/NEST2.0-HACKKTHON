from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str
    PROJECT_NAME: str = "NEST 2.0 – Integrated Trial Insights"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()
