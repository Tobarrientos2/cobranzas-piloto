import os
from functools import lru_cache

from dotenv import load_dotenv
from pydantic import BaseModel

load_dotenv()


class Settings(BaseModel):
    kobra_api_key: str
    kobra_signing_secret: str
    kobra_base_url: str = "https://kobra.remora-ia.com"
    database_url: str
    env: str = "dev"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings(
        kobra_api_key=os.environ["KOBRA_API_KEY"],
        kobra_signing_secret=os.environ["KOBRA_SIGNING_SECRET"],
        kobra_base_url=os.environ.get("KOBRA_BASE_URL", "https://kobra.remora-ia.com"),
        database_url=os.environ["DATABASE_URL"],
        env=os.environ.get("ENV", "dev"),
    )
