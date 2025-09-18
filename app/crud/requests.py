import csv, os, uuid, datetime
from typing import List, Dict, Optional
from app.core.config import settings
from app.schemas.user import RequestCreate, RequestOut, RequestUpdate

FIELDS = ["id","type","username","email","department_code","status","created_at","approved_by","requester"]

def _ensure_file():
    os.makedirs(os.path.dirname(settings.REQUESTS_FILE), exist_ok=True)
    if not os.path.exists(settings.REQUESTS_FILE):
        with open(settings.REQUESTS_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS)
            writer.writeheader()

def _load_all() -> List[Dict[str,str]]:
    _ensure_file()
    with open(settings.REQUESTS_FILE, "r", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def _save_all(rows: List[Dict[str,str]]):
    with open(settings.REQUESTS_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        for r in rows:
            writer.writerow(r)

def list_requests() -> List[RequestOut]:
    rows = _load_all()
    return [RequestOut(**r) for r in rows]

def create_request(req: RequestCreate, requester: str) -> RequestOut:
    rows = _load_all()
    rid = str(uuid.uuid4())
    record = {
        "id": rid,
        "type": req.type,
        "username": req.username or "",
        "email": req.email or "",
        "department_code": req.department_code or "",
        "status": "pending",
        "created_at": datetime.datetime.utcnow().isoformat(),
        "approved_by": "",
        "requester": requester,
    }
    rows.append(record)
    _save_all(rows)
    return RequestOut(**record)

def update_request_status(rid: str, update: RequestUpdate, approver: str) -> RequestOut:
    rows = _load_all()
    for r in rows:
        if r["id"] == rid:
            if update.status:
                r["status"] = update.status
            r["approved_by"] = approver
            _save_all(rows)
            return RequestOut(**r)
    raise ValueError("Request not found")
