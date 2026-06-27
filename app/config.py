from dotenv import load_dotenv
import os

load_dotenv()

class Settings:
    PROJECT_NAME = "NutriGuard AI"
    VERSION = "1.0.0"

    QDRANT_HOST = os.getenv("QDRANT_HOST", "localhost")
    QDRANT_PORT = int(os.getenv("QDRANT_PORT", 6333))

    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")

settings = Settings()