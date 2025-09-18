from fastapi import APIRouter, Depends
from app.core.security import get_current_active_user
from app.schemas.user import UserOut

router = APIRouter(tags=["items"])

@router.get("/items")
def list_items(current_user: UserOut = Depends(get_current_active_user)):
    # Example protected endpoint
    return [{"id": 1, "name": "Widget"}, {"id": 2, "name": "Gadget"}]
