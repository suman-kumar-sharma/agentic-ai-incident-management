from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    app_env: str = "local"
    app_name: str = "Agentic Incident Intelligence"
    api_prefix: str = "/api/v1"
    ollama_base_url: str = "http://host.docker.internal:11434"
    ollama_chat_model: str = "qwen2.5:3b"
    ollama_embedding_model: str = "nomic-embed-text"
    qdrant_url: str = "http://qdrant:6333"
    qdrant_collection: str = "incident_knowledge"
    rag_top_k: int = 5
    rag_score_threshold: float = 0.25
    llm_timeout_seconds: float = 150
    llm_max_retries: int = 2
    database_url: str = "postgresql+psycopg://postgres:postgres@host.docker.internal:5432/incident_intelligence"

settings = Settings()
