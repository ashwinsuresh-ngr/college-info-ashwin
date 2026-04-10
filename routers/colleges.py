import math
from fastapi import APIRouter, HTTPException, Request, Depends, Query
from bson import ObjectId
from auth_utils import require_user, require_admin
from models import CollegeCreate, CollegeUpdate

router = APIRouter(prefix="/api/colleges", tags=["colleges"])

PAGE_SIZE = 20


def get_col(request: Request):
    return request.app.state.db["colleges"]


def serialize(doc: dict) -> dict:
    doc["id"] = str(doc.pop("_id"))
    return doc


# ── Public / user endpoints ──────────────────────────────────────

@router.get("")
def list_colleges(
    request: Request,
    page: int = Query(1, ge=1),
    state: str = "",
    search: str = "",
    user=Depends(require_user),
):
    col = get_col(request)
    query = {}
    if state:
        query["state"] = state
    if search:
        query["college_name"] = {"$regex": search, "$options": "i"}

    total = col.count_documents(query)
    total_pages = max(1, math.ceil(total / PAGE_SIZE))
    page = min(page, total_pages)

    colleges = [
        serialize(c)
        for c in col.find(query).sort("ranking", 1).skip((page - 1) * PAGE_SIZE).limit(PAGE_SIZE)
    ]
    return {"colleges": colleges, "page": page, "total_pages": total_pages, "total": total}


@router.get("/{ranking}")
def get_college(ranking: int, request: Request, user=Depends(require_user)):
    col = get_col(request)
    college = col.find_one({"ranking": ranking})
    if not college:
        raise HTTPException(status_code=404, detail="College not found")
    return serialize(college)


# ── Admin endpoints ──────────────────────────────────────────────

@router.post("", status_code=201)
def create_college(body: CollegeCreate, request: Request, user=Depends(require_admin)):
    col = get_col(request)
    if col.find_one({"ranking": body.ranking}):
        raise HTTPException(status_code=400, detail="College with this ranking already exists")
    doc = body.model_dump(exclude_none=True)
    result = col.insert_one(doc)
    return {"id": str(result.inserted_id)}


@router.put("/{id}")
def update_college(id: str, body: CollegeUpdate, request: Request, user=Depends(require_admin)):
    col = get_col(request)
    result = col.update_one({"_id": ObjectId(id)}, {"$set": body.model_dump(exclude_none=True)})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="College not found")
    return {"message": "Updated"}


@router.delete("/{id}", status_code=204)
def delete_college(id: str, request: Request, user=Depends(require_admin)):
    col = get_col(request)
    result = col.delete_one({"_id": ObjectId(id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="College not found")
