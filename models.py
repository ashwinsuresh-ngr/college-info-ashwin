from typing import Optional, List
from pydantic import BaseModel, Field, HttpUrl


# ── Auth ─────────────────────────────────────────────────────────

class RegisterRequest(BaseModel):
    username: str
    password: str
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ── Department ───────────────────────────────────────────────────

class TopPlacement(BaseModel):
    student_name: str
    company: Optional[str] = None
    package: Optional[str] = None


class Department(BaseModel):
    name: str
    hod: Optional[str] = None
    students_count: Optional[int] = None
    placement_count_2025: Optional[int] = None
    top_placements: Optional[List[TopPlacement]] = None


# ── Alumni ───────────────────────────────────────────────────────

class AlumniEntry(BaseModel):
    name: str
    linkedin: Optional[str] = None


class NotableAlumni(BaseModel):
    entrepreneurs: List[AlumniEntry] = []
    researchers: List[AlumniEntry] = []
    managers: List[AlumniEntry] = []
    senior_engineers: List[AlumniEntry] = []


# ── College ──────────────────────────────────────────────────────

class CollegeCreate(BaseModel):
    college_name: str
    location: str
    state: str
    ranking: Optional[int] = None
    nirf_rank: Optional[int] = None
    contact_info: Optional[str] = None
    linkedin: Optional[str] = None
    website_link: Optional[str] = None
    graduated_students: Optional[int] = None
    placed_students: Optional[int] = None
    students_working_abroad: Optional[int] = None
    departments: Optional[List[Department]] = None
    notable_alumni: Optional[NotableAlumni] = None


class CollegeUpdate(CollegeCreate):
    pass


# ── Favorites ────────────────────────────────────────────────────

class FavoriteRequest(BaseModel):
    college_ranking: int
