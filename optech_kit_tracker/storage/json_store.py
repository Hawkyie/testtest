import json
from pathlib import Path
import csv
from models.device import create_device_from_api, refresh_device_from_api
from typing import Iterable, Union


HEADER_MAP = {
    "name": "device_name",
    "type": "device_type",
    "model": "model",
    "serial": "serial_number",
    "op": "kit_id",
    "description": "notes",
    "stream_url": "stream_url",
    "lat": "lat",
    "lon": "lon",
    "battery": "battery_pct",
}
    
DATA_FILE = Path(__file__).parent /  "devices.json"
DATA_FILE = DATA_FILE.resolve()

def load_data():

    if not DATA_FILE.exists():
        return []
    try:
        with DATA_FILE.open("r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, list):
            return []
    except json.JSONDecodeError:
        print("Error: The file contains invalid JSON.")
        return []
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        return []
    
    return data

def save_data(data):

    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)

    try:
        with DATA_FILE.open('w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        
def init_store():
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not DATA_FILE.exists():
        with DATA_FILE.open('w', encoding='utf-8') as f:
            json.dump([], f, ensure_ascii=False, indent=2)
                   
def import_device_json(path: Union[str, Path]):
    """Load a single JSON file (object or list of objects) and upsert each payload."""
    path = Path(path)
    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)

    results = []
    if isinstance(data, list):
        for obj in data:
            results.append(upsert_device_from_api(obj))
    elif isinstance(data, dict):
        results.append(upsert_device_from_api(data))
    else:
        raise ValueError(f"Unsupported JSON in {path}: expected object or list")

    return results

def import_device_json_dir(dir_path: Union[str, Path]):
    """Import all .json files in a directory (non-recursive) and return a summary."""
    dir_path = Path(dir_path)
    actions = {"created": 0, "updated": 0, "no_change": 0}
    for p in sorted(dir_path.glob("*.json")):
        for res in import_device_json(p):
            actions[res["action"]] = actions.get(res["action"], 0) + 1
    return actions
   
def upsert_device_from_api(payload: dict):
    devices = load_data()
    serial = payload.get("serial")
    if not serial:
        raise ValueError("Payload missing 'serial' – cannot upsert without a stable key.")
    model = payload.get("model")
    
    existing = next(
        (d for d in devices
         if d.get("serial_number") == serial and (not model or d.get("model") == model)),
        None
    )

    if existing:
        changed = refresh_device_from_api(existing, payload)
        action = "updated" if changed == "updated" else "no_change"
    else:
        new_dev = create_device_from_api(payload)
        devices.append(new_dev)
        action = "created"

    save_data(devices)
    return {"action": action, "serial": serial or "unknown"}
        