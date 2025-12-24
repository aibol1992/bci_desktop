from dataclasses import dataclass
import os
from dotenv import load_dotenv

load_dotenv()

@dataclass(frozen=True)
class AppConfig:
    cortex_url: str = os.getenv("CORTEX_URL", "wss://localhost:6868")
    client_id: str = os.getenv("EMOTIV_CLIENT_ID", "")
    client_secret: str = os.getenv("EMOTIV_CLIENT_SECRET", "")
    license_key: str = os.getenv("EMOTIV_LICENSE", "")
    lang: str = os.getenv("APP_LANG", "kz")

CONFIG = AppConfig()
