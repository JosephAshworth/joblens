from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    openai_api_key: str = ""
    database_url: str = "postgresql://user:password@postgres:5432/joblens"
    chroma_persist_dir: str = "./chroma_db"


settings = Settings()
