"""Configuracion centralizada de la aplicacion.

Toda la configuracion se lee desde variables de entorno (o un archivo .env),
evitando acoplar la aplicacion a rutas fijas de un computador concreto.
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Ajustes de la aplicacion cargados desde el entorno."""

    app_name: str = "ProcessHub"
    environment: str = "development"

    # Por defecto SQLite local; compatible con PostgreSQL cambiando la URL.
    database_url: str = "sqlite:///./processhub.db"

    # Directorio de respaldos de la base de datos.
    backup_dir: str = "./backups"

    # Origenes permitidos para CORS (lista separada por comas en el .env).
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    # --- Integracion con IA (Gemini) ---
    # Clave de API de Google Gemini. Se deja vacia por defecto; se configura en
    # el archivo .env (nunca en el codigo). Si esta vacia, la funcion de IA
    # queda deshabilitada y la API responde indicandolo.
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.0-flash"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origins_list(self) -> list[str]:
        """Devuelve los origenes CORS como lista limpia."""
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def is_sqlite(self) -> bool:
        return self.database_url.startswith("sqlite")

    @property
    def ai_enabled(self) -> bool:
        """La IA esta disponible solo si hay una clave configurada."""
        return bool(self.gemini_api_key.strip())


@lru_cache
def get_settings() -> Settings:
    """Devuelve una instancia unica (cacheada) de Settings."""
    return Settings()


settings = get_settings()
