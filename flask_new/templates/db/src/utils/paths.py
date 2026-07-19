import os
from pathlib import Path
from dotenv import load_dotenv
load_dotenv()

BASE_DIR = Path(__file__).parent.parent.resolve()

DISK_DIR = Path(os.getenv("DISKDIR", BASE_DIR / "disk")).resolve()
DISK_DIR.mkdir(exist_ok=True)

DB_DIR = DISK_DIR / "db"
DB_DIR.mkdir(exist_ok=True)
db_path = DB_DIR / "db.sqlite3"

UPLOADS_DIR = DISK_DIR / "uploads"
UPLOADS_DIR.mkdir(exist_ok=True)
