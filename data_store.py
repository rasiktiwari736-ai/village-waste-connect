"""JSON-backed data persistence for Sakodara Waste Connect."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any

DATA_DIR = Path(__file__).parent / "data"
REQUESTS_FILE = DATA_DIR / "requests.json"
REPORTS_FILE = DATA_DIR / "reports.json"

VILLAGE_LOCATIONS: dict[str, tuple[float, float]] = {
    "Sakodara - Main Road": (23.2599, 77.4126),
    "Sakodara - Pond Area": (23.2615, 77.4148),
    "Sakodara - Temple Street": (23.2584, 77.4112),
    "Sakodara - Market Chowk": (23.2606, 77.4105),
    "Sakodara - School Road": (23.2572, 77.4139),
    "Sakodara - Panchayat Bhawan": (23.2592, 77.4155),
    "Sakodara - Agri Fields East": (23.2624, 77.4170),
}

WASTE_TYPES = [
    "Plastic",
    "Organic Waste",
    "Agricultural Residue",
    "Other / Mixed",
]

STATUS_STEPS = [
    "Request Received",
    "Pickup Scheduled",
    "Collected",
]


def _seed_requests() -> list[dict[str, Any]]:
    """Create initial realistic dataset matching the Sakodara prototype metrics (120 total: 95 collected, 25 pending)."""
    locations = list(VILLAGE_LOCATIONS.keys())
    # Distribution roughly: Plastic 60% (72), Organic 30% (36), Agri/Other 10% (12)
    waste_pool = (["Plastic"] * 72) + (["Organic Waste"] * 36) + (["Agricultural Residue"] * 8) + (["Other / Mixed"] * 4)
    # Weight Main Road and Pond Area higher as top affected areas
    loc_weights = [0, 0, 0, 1, 1, 1, 2, 3, 4, 5, 6]

    records: list[dict[str, Any]] = []
    for idx in range(1, 121):
        req_id = f"SWC-{idx:03d}"
        loc = locations[loc_weights[idx % len(loc_weights)]]
        waste = waste_pool[(idx - 1) % len(waste_pool)]
        is_collected = idx <= 95
        if is_collected:
            status = "Collected"
            scheduled_at = "25 Dec, 02:00 PM"
            collected_at = "25 Dec, 05:15 PM"
        elif idx % 2 == 0:
            status = "Pickup Scheduled"
            scheduled_at = "25 Dec, 04:00 PM"
            collected_at = ""
        else:
            status = "Request Received"
            scheduled_at = ""
            collected_at = ""

        records.append(
            {
                "id": req_id,
                "resident_name": f"Villager #{idx}",
                "location": loc,
                "waste_type": waste,
                "quantity": "Medium (5-15 kg)" if idx % 3 else "Small (<5 kg)",
                "notes": "Household segregated pickup",
                "photo_name": "",
                "status": status,
                "received_at": "25 Dec, 10:00 AM",
                "scheduled_at": scheduled_at,
                "collected_at": collected_at,
                "lat": VILLAGE_LOCATIONS[loc][0],
                "lon": VILLAGE_LOCATIONS[loc][1],
            }
        )
    return records


def _seed_reports() -> list[dict[str, Any]]:
    return [
        {
            "id": "RPT-001",
            "location": "Sakodara - Main Road",
            "issue": "Plastic wrappers near bus stop",
            "severity": "High",
            "reported_at": "25 Dec, 09:15 AM",
            "status": "Scheduled for Cleanup",
        },
        {
            "id": "RPT-002",
            "location": "Sakodara - Pond Area",
            "issue": "Organic & plastic waste dumped near pond edge",
            "severity": "High",
            "reported_at": "25 Dec, 11:30 AM",
            "status": "Open",
        },
    ]


def ensure_data_files() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not REQUESTS_FILE.exists():
        REQUESTS_FILE.write_text(json.dumps(_seed_requests(), indent=2), encoding="utf-8")
    if not REPORTS_FILE.exists():
        REPORTS_FILE.write_text(json.dumps(_seed_reports(), indent=2), encoding="utf-8")


def load_requests() -> list[dict[str, Any]]:
    ensure_data_files()
    return json.loads(REQUESTS_FILE.read_text(encoding="utf-8"))


def save_requests(requests: list[dict[str, Any]]) -> None:
    ensure_data_files()
    REQUESTS_FILE.write_text(json.dumps(requests, indent=2), encoding="utf-8")


def add_request(
    resident_name: str,
    location: str,
    waste_type: str,
    quantity: str,
    notes: str,
    photo_name: str = "",
) -> dict[str, Any]:
    requests = load_requests()
    next_num = len(requests) + 1
    now_str = datetime.now().strftime("%d %b, %I:%M %p")
    lat, lon = VILLAGE_LOCATIONS.get(location, (23.2599, 77.4126))
    new_req = {
        "id": f"SWC-{next_num:03d}",
        "resident_name": resident_name.strip() or "Sakodara Resident",
        "location": location,
        "waste_type": waste_type,
        "quantity": quantity,
        "notes": notes.strip(),
        "photo_name": photo_name,
        "status": "Request Received",
        "received_at": now_str,
        "scheduled_at": "",
        "collected_at": "",
        "lat": lat,
        "lon": lon,
    }
    requests.append(new_req)
    save_requests(requests)
    return new_req


def update_request_status(req_id: str, new_status: str) -> bool:
    requests = load_requests()
    now_str = datetime.now().strftime("%d %b, %I:%M %p")
    for req in requests:
        if req["id"] == req_id:
            req["status"] = new_status
            if new_status == "Pickup Scheduled" and not req.get("scheduled_at"):
                req["scheduled_at"] = now_str
            elif new_status == "Collected":
                if not req.get("scheduled_at"):
                    req["scheduled_at"] = now_str
                req["collected_at"] = now_str
            save_requests(requests)
            return True
    return False


def load_reports() -> list[dict[str, Any]]:
    ensure_data_files()
    return json.loads(REPORTS_FILE.read_text(encoding="utf-8"))


def add_report(location: str, issue: str, severity: str) -> dict[str, Any]:
    reports = load_reports()
    new_rpt = {
        "id": f"RPT-{len(reports) + 1:03d}",
        "location": location,
        "issue": issue.strip(),
        "severity": severity,
        "reported_at": datetime.now().strftime("%d %b, %I:%M %p"),
        "status": "Open",
    }
    reports.append(new_rpt)
    REPORTS_FILE.write_text(json.dumps(reports, indent=2), encoding="utf-8")
    return new_rpt
