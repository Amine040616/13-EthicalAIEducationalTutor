# ─────────────────────────────────────────────────────────────────────────────
# settings.py
#
# Responsibilities:
#   • Load configuration from .env
#   • Validate required environment variables
#   • Centralize application settings
#   • Expose strongly typed configuration values
#   • Prevent hardcoded secrets in source code
# ─────────────────────────────────────────────────────────────────────────────

# ── 1. Import dependencies ───────────────────────────────────────────────────

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


# ── 2. Define application settings class ─────────────────────────────────────
#       Pydantic automatically:
#       • Reads values from .env
#       • Converts types
#       • Validates configuration
#       • Raises useful errors when values are missing

class Settings(BaseSettings):
    """
    Centralized application configuration.

    All configuration values come from:
        .env

    Example:
        GROQ_API_KEY=xxxx
        GROQ_MODEL=llama-3.3-70b-versatile
    """

    # ─────────────────────────────────────────────────────────────────────────
    # GROQ CONFIGURATION
    # ─────────────────────────────────────────────────────────────────────────

    GROQ_API_KEY: str = Field(
        ...,
        description="Groq API key",
    )

    GROQ_MODEL: str = Field(
        default="llama-3.3-70b-versatile",
        description="Groq model name",
    )

    APP_ENV: str = Field(
        default="development",
        description="Runtime environment: development, test, staging, or production",
    )

    ENFORCE_PRODUCTION_CONFIG: bool = Field(
        default=True,
        description="Fail startup in production when critical hardening checks fail",
    )

    # ─────────────────────────────────────────────────────────────────────────
    # LLM CONFIGURATION
    # ─────────────────────────────────────────────────────────────────────────

    TEMPERATURE: float = Field(
        default=0.3,
        ge=0.0,
        le=2.0,
    )

    MAX_TOKENS: int = Field(
        default=1000,
        gt=0,
    )

    # ─────────────────────────────────────────────────────────────────────────
    # MEMORY CONFIGURATION
    # ─────────────────────────────────────────────────────────────────────────

    MAX_HISTORY_MESSAGES: int = Field(
        default=10,
        gt=0,
    )

    MEMORY_DB_PATH: str = Field(
        default="data/conversations.sqlite3",
        description="SQLite database path for persisted conversation memory",
    )

    DATABASE_URL: str = Field(
        default="sqlite:///data/edtut.sqlite3",
        description="SQLAlchemy database URL; use PostgreSQL URL in production",
    )

    # ─────────────────────────────────────────────────────────────────────────
    # SAFETY CONFIGURATION
    # ─────────────────────────────────────────────────────────────────────────

    ENABLE_SAFEGUARD: bool = Field(
        default=True,
    )

    ENABLE_SEMANTIC_SAFETY: bool = Field(
        default=True,
        description="Use Groq to verify blocked/ambiguous prompts",
    )

    # ─────────────────────────────────────────────────────────────────────────
    # RATE LIMIT CONFIGURATION
    # ─────────────────────────────────────────────────────────────────────────

    RATE_LIMIT: str = Field(
        default="5/minute",
    )

    ALLOWED_ORIGINS: list[str] = Field(
        default=["http://127.0.0.1:8000", "http://localhost:8000"],
        description="Browser origins allowed to call this API",
    )

    ALLOWED_HOSTS: list[str] = Field(
        default=["127.0.0.1", "localhost", "testserver"],
        description="HTTP hostnames accepted by TrustedHostMiddleware",
    )

    MAX_REQUEST_BYTES: int = Field(
        default=12_000_000,
        gt=0,
        description="Maximum accepted HTTP request size in bytes",
    )

    JWT_SECRET_KEY: str = Field(
        default="change-me-in-production",
        min_length=16,
        description="Secret used to sign local JWT tokens",
    )

    JWT_ALGORITHM: str = Field(
        default="HS256",
    )

    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(
        default=30,
        gt=0,
    )

    REFRESH_TOKEN_EXPIRE_DAYS: int = Field(
        default=7,
        gt=0,
    )

    GROQ_INPUT_COST_PER_1M_TOKENS: float = Field(
        default=0.0,
        ge=0.0,
        description="Estimated input token cost per 1M tokens",
    )

    GROQ_OUTPUT_COST_PER_1M_TOKENS: float = Field(
        default=0.0,
        ge=0.0,
        description="Estimated output token cost per 1M tokens",
    )

    UPLOAD_STORAGE_PATH: str = Field(
        default="storage/uploads",
        description="Local path for uploaded source documents",
    )

    STORAGE_BACKEND: str = Field(
        default="local",
        description="Document storage backend. Supported now: local.",
    )

    STORAGE_BACKUP_PATH: str = Field(
        default="storage/backups",
        description="Local path for storage and FAISS backups",
    )

    STORAGE_RETENTION_DAYS: int = Field(
        default=365,
        gt=0,
        description="Retention target in days for uploaded documents and backups",
    )

    S3_BUCKET: str = Field(
        default="",
        description="Future S3-compatible storage bucket name",
    )

    S3_PREFIX: str = Field(
        default="",
        description="Future S3-compatible object key prefix",
    )

    S3_ENDPOINT_URL: str = Field(
        default="",
        description="Future S3-compatible endpoint URL",
    )

    MAX_UPLOAD_BYTES: int = Field(
        default=10_000_000,
        gt=0,
        description="Maximum uploaded document size in bytes",
    )

    ALLOWED_UPLOAD_EXTENSIONS: list[str] = Field(
        default=[".txt", ".pdf", ".docx"],
        description="Document extensions accepted for RAG ingestion",
    )

    FAISS_INDEX_PATH: str = Field(
        default="storage/faiss",
        description="Local path for FAISS indexes and metadata",
    )

    EMBEDDING_MODEL_NAME: str = Field(
        default="sentence-transformers/all-MiniLM-L6-v2",
        description="Local SentenceTransformers embedding model",
    )

    EMBEDDING_CACHE_PATH: str = Field(
        default="storage/embeddings",
        description="Local cache path for downloaded embedding models",
    )

    RAG_CHUNK_SIZE: int = Field(
        default=900,
        gt=100,
    )

    RAG_CHUNK_OVERLAP: int = Field(
        default=150,
        ge=0,
    )

    RAG_TOP_K: int = Field(
        default=4,
        gt=0,
    )

    @field_validator("ALLOWED_ORIGINS", mode="before")
    @classmethod
    def parse_allowed_origins(cls, value):
        if isinstance(value, str):
            return [
                origin.strip()
                for origin in value.split(",")
                if origin.strip()
            ]
        return value

    @field_validator("ALLOWED_HOSTS", mode="before")
    @classmethod
    def parse_allowed_hosts(cls, value):
        if isinstance(value, str):
            return [
                host.strip()
                for host in value.split(",")
                if host.strip()
            ]
        return value

    @field_validator("ALLOWED_UPLOAD_EXTENSIONS", mode="before")
    @classmethod
    def parse_upload_extensions(cls, value):
        if isinstance(value, str):
            return [
                extension.strip().lower()
                for extension in value.split(",")
                if extension.strip()
            ]
        return value

    # ─────────────────────────────────────────────────────────────────────────
    # PYDANTIC SETTINGS CONFIGURATION
    # ─────────────────────────────────────────────────────────────────────────

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )


# ── 3. Create singleton settings instance ────────────────────────────────────
#       Import this object everywhere in the application.
#
# Example:
#
# from config.settings import settings
# print(settings.GROQ_MODEL)

settings = Settings()
