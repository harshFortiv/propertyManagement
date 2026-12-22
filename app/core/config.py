from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parents[2]
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR / 'property_recommendations.db'}")
APP_NAME = "Fortiv AI Property Recommendations"
PROPERTY_MEDIA_ROOT = Path(os.getenv("PROPERTY_MEDIA_ROOT", BASE_DIR / "storage" / "properties"))
