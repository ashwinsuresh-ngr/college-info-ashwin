from fastapi import APIRouter, HTTPException, Request, Depends
from auth_utils import require_user
from models import FavoriteRequest

router = APIRouter(prefix="/api/favorites", tags=["favorites"])

MAX_FAVORITES = 5


def get_db(request: Request):
    return request.app.state.db


@router.get("")
def get_favorites(request: Request, user=Depends(require_user)):
    db = get_db(request)
    doc = db["users"].find_one({"username": user["sub"]}, {"favorites": 1})
    favorites = doc.get("favorites", []) if doc else []
    colleges = list(db["colleges"].find({"ranking": {"$in": favorites}}, {"_id": 0}))
    return {"favorites": colleges}


@router.post("")
def add_favorite(body: FavoriteRequest, request: Request, user=Depends(require_user)):
    db = get_db(request)
    doc = db["users"].find_one({"username": user["sub"]}, {"favorites": 1})
    if not doc:
        raise HTTPException(status_code=404, detail="User not found")

    favorites = doc.get("favorites", [])
    if body.college_ranking in favorites:
        raise HTTPException(status_code=400, detail="Already in favorites")
    if len(favorites) >= MAX_FAVORITES:
        raise HTTPException(status_code=400, detail=f"Favorites limit reached (max {MAX_FAVORITES})")

    if not db["colleges"].find_one({"ranking": body.college_ranking}):
        raise HTTPException(status_code=404, detail="College not found")

    db["users"].update_one(
        {"username": user["sub"]},
        {"$push": {"favorites": body.college_ranking}},
    )
    return {"message": "Added to favorites"}


@router.delete("/{college_ranking}")
def remove_favorite(college_ranking: int, request: Request, user=Depends(require_user)):
    db = get_db(request)
    result = db["users"].update_one(
        {"username": user["sub"]},
        {"$pull": {"favorites": college_ranking}},
    )
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="College not in favorites")
    return {"message": "Removed from favorites"}
