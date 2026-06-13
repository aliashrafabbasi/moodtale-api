from fastapi import APIRouter

from schemas.chat import MoodsResponse, MoodItem
from services.prompt_loader import list_available_moods

router = APIRouter(prefix="/moods", tags=["Moods"])


@router.get("", response_model=MoodsResponse)
def list_moods():
    mood_ids = list_available_moods()
    moods = [MoodItem(id=m, label=m.replace("_", " ").title()) for m in mood_ids]
    return {"success": True, "total": len(moods), "moods": moods}
