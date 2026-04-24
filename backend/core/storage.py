import os
import json
from typing import Dict, Optional, List
from backend.utils.config import STRUCTURED_DIR


def save(doc_id: str, data: Dict):
    path = os.path.join(STRUCTURED_DIR, f"{doc_id}.json")
    with open(path, 'w') as f:
        json.dump(data, f, indent=2)


def load(doc_id: str) -> Optional[Dict]:
    path = os.path.join(STRUCTURED_DIR, f"{doc_id}.json")
    if not os.path.exists(path):
        return None
    with open(path, 'r') as f:
        return json.load(f)


def list_all() -> List[Dict]:
    docs = []
    for fname in os.listdir(STRUCTURED_DIR):
        if fname.endswith('.json'):
            with open(os.path.join(STRUCTURED_DIR, fname), 'r') as f:
                docs.append(json.load(f))
    return docs


def delete(doc_id: str):
    path = os.path.join(STRUCTURED_DIR, f"{doc_id}.json")
    if os.path.exists(path):
        os.remove(path)
