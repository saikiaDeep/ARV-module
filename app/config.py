import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configuration constants
EXCEL_FOLDER = "Excel"
DOCS_BASE_DIR = "Docs/AIEngg"
UPLOAD_FOLDER = "uploads"

# Create necessary directories
for folder in [EXCEL_FOLDER, DOCS_BASE_DIR, UPLOAD_FOLDER]:
    os.makedirs(folder, exist_ok=True)

# Role options
ROLES = [
    "AI Engineer",
]
