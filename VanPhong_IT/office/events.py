import json
import threading
from datetime import datetime

from paths import LOG_DIR


class RunLog:
    """Ghi mọi sự kiện của một lần giao việc ra file JSONL và terminal."""

    def __init__(self):
        self.path = LOG_DIR / f"run_{datetime.now():%Y%m%d_%H%M%S}.jsonl"
        self._lock = threading.Lock()      # nhiều luồng cùng ghi thì dòng không bị xen kẽ

    def emit(self, type_, **data):
        ev = {"time": datetime.now().strftime("%H:%M:%S"), "type": type_, **data}
        line = json.dumps(ev, ensure_ascii=False) + "\n"
        with self._lock:
            with open(self.path, "a", encoding="utf-8") as f:
                f.write(line)
        print(f"[{ev['time']}] {type_:<12} {data.get('agent', ''):<10} {data.get('msg', '')}", flush=True)
        return ev