# CSV-backed FastAPI Auth App

## Quick Start
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Admin seed user: `sysadmin` / `admin123`

Token endpoint: `POST /api/v1/token` (OAuth2PasswordRequestForm)  
JSON login: `POST /api/v1/login`

### Key Routes
- POST `/api/v1/register`
- POST `/api/v1/token`
- POST `/api/v1/login`
- GET  `/api/v1/sysadmin` (admin only)
- GET  `/api/v1/sysadmin/ud` (admin only)
- GET  `/api/v1/sysadmin/dashboard` (admin only)
- GET/POST/PUT/DELETE `/api/v1/sysadmin/user` (admin only; PUT/DELETE are `/.../user/{username}`)
- GET  `/api/v1/sysadmin/user/requests` (admin only)
- PUT  `/api/v1/sysadmin/user/requests/{rid}` (admin only)
- GET  `/api/v1/user` (me)
- GET/PUT `/api/v1/user/profile`
- POST `/api/v1/user/requests` (create password reset / user create request)

Data stored in CSV under `./data/` (configurable via `.env`).
