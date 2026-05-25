import json
import time
from pathlib import Path
from datetime import datetime
from typing import Any, Dict
from .config import TRACES_DIR

def log_trace(question_id: str, system_name: str, trace_data: Dict[str, Any]):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{timestamp}_{system_name}_{question_id}.json"
    filepath = TRACES_DIR / filename
    
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(trace_data, f, indent=2, ensure_ascii=False)

def estimate_tokens(text: str) -> int:
    # Very rough estimate: 1 token ~= 4 characters
    return len(text) // 4
