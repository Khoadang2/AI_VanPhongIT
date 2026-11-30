import json
from datetime import datetime
from pathlib import Path

LOG_DIR = Path(__file__).parent / "logs"
LOG_DIR.mkdir(exist_ok=True)


class RunLog:
    """Ghi mọi sự kiện của một lần giao việc ra file và terminal."""

    def __init__(self):
        self.path = LOG_DIR / f"run_{datetime.now():%Y%m%d_%H%M%S}.jsonl"

    def emit(self, type_, **data):
        ev = {"time": datetime.now().strftime("%H:%M:%S"), "type": type_, **data}
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(ev, ensure_ascii=False) + "\n")
        print(f"[{ev['time']}] {type_:<12} {data.get('agent', ''):<10} {data.get('msg', '')}", flush=True)
        return ev