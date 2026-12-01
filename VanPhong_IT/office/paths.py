from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
OFFICE_DIR = ROOT_DIR / "office"
WEB_DIR = ROOT_DIR / "web"
STATIC_DIR = WEB_DIR / "static"
TOOLS_DIR = ROOT_DIR / "tools"
SKILLS_DIR = ROOT_DIR / "skills"
DATA_DIR = ROOT_DIR / "data"
LOG_DIR = ROOT_DIR / "logs"
UPLOAD_DIR = ROOT_DIR / "uploads"
WORKSPACE_DIR = ROOT_DIR / "workspace"

for _d in (DATA_DIR, LOG_DIR, WORKSPACE_DIR):
    _d.mkdir(exist_ok=True)