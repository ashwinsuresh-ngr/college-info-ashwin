import os
import math
from fastapi import FastAPI, Request, Form, HTTPException, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware
from dotenv import load_dotenv
from pymongo import MongoClient
from bson import ObjectId
import uvicorn

from routers import auth, colleges, favorites

load_dotenv()

app = FastAPI(title="Engineering Colleges India")
app.add_middleware(SessionMiddleware, secret_key=os.environ["SECRET_KEY"])
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

client = MongoClient(os.environ["MONGO_URI"])
db = client[os.environ["DB_NAME"]]
col = db["colleges"]

# Attach db to app state for API routers
app.state.db = db

# Register API routers
app.include_router(auth.router)
app.include_router(colleges.router)
app.include_router(favorites.router)

PAGE_SIZE = int(os.getenv("COUNT_PER_PAGE", 20))
ADMIN_USERNAME = os.environ["ADMIN_USERNAME"]
ADMIN_PASSWORD = os.environ["ADMIN_PASSWORD"]


# ── Auth helpers ─────────────────────────────────────────────────

def is_logged_in(request: Request) -> bool:
    return request.session.get("admin_logged_in") is True


def require_login(request: Request):
    if not is_logged_in(request):
        raise HTTPException(status_code=302, headers={"Location": "/admin/login"})


# ── Public routes ────────────────────────────────────────────────

@app.get("/", response_class=HTMLResponse)
async def home(request: Request, page: int = 1, state: str = "", search: str = ""):
    if not is_logged_in(request):
        return RedirectResponse("/admin/login", status_code=302)
    query = {}
    if state:
        query["state"] = state
    if search:
        query["college_name"] = {"$regex": search, "$options": "i"}

    total = col.count_documents(query)
    total_pages = max(1, math.ceil(total / PAGE_SIZE))
    page = max(1, min(page, total_pages))

    colleges = list(
        col.find(query, {"_id": 0})
        .sort("ranking", 1)
        .skip((page - 1) * PAGE_SIZE)
        .limit(PAGE_SIZE)
    )
    states = sorted(col.distinct("state"))

    return templates.TemplateResponse(request, "index.html", {
        "colleges": colleges,
        "states": states,
        "selected_state": state,
        "search": search,
        "page": page,
        "total_pages": total_pages,
        "total": total,
    })


def build_college_info(college: dict, placement_pct: float) -> dict:
    """Generate rich contextual info for a college based on its data."""
    name = college.get("college_name", "")
    state = college.get("state", "")
    location = college.get("location", "")
    nirf_rank = college.get("nirf_rank")

    # Tier classification — prefer NIRF rank, fall back to internal ranking
    internal_ranking = college.get("ranking", 999)
    if nirf_rank and isinstance(nirf_rank, int):
        rank_for_tier = nirf_rank
    elif nirf_rank == "101-150":
        rank_for_tier = 125
    else:
        rank_for_tier = internal_ranking

    if rank_for_tier <= 10:
        tier = "premier"
    elif rank_for_tier <= 30:
        tier = "top"
    elif rank_for_tier <= 75:
        tier = "good"
    else:
        tier = "emerging"

    # Courses by state/tier
    if "IIT" in name or "BITS" in name:
        courses = ["CSE", "AI & ML", "Data Science", "ECE", "Mechanical", "Civil", "Chemical", "Aerospace"]
        fees_range = "₹2.5L – ₹3.5L / year"
        entrance_exams = "JEE Advanced / BITSAT"
        affiliation = "Autonomous (Deemed University)"
        approved_by = "AICTE, UGC, NAAC A++"
        avg_package = "₹18 – 25 LPA"
        highest_package = "₹1.2 Cr+"
        top_recruiters = ["Google", "Microsoft", "Amazon", "Goldman Sachs", "DE Shaw", "Uber", "Apple"]
    elif "NIT" in name or "JNTUH" in name or "Osmania" in name:
        courses = ["CSE", "ECE", "EEE", "Mechanical", "Civil", "IT", "Chemical"]
        fees_range = "₹1.5L – ₹2.5L / year"
        entrance_exams = "JEE Main / EAMCET / KCET"
        affiliation = "Autonomous (NIT / State University)"
        approved_by = "AICTE, UGC, NAAC A+"
        avg_package = "₹10 – 16 LPA"
        highest_package = "₹45 LPA+"
        top_recruiters = ["TCS", "Infosys", "Wipro", "Cognizant", "Amazon", "Capgemini", "L&T"]
    elif tier in ("premier", "top"):
        courses = ["CSE", "AI & ML", "ECE", "EEE", "Mechanical", "IT", "Civil"]
        fees_range = "₹1.2L – ₹2L / year"
        entrance_exams = "JEE Main / EAMCET / KCET / TANCET"
        affiliation = "Anna University / JNTUH / VTU"
        approved_by = "AICTE, NAAC A"
        avg_package = "₹6 – 10 LPA"
        highest_package = "₹28 LPA+"
        top_recruiters = ["TCS", "Infosys", "Wipro", "HCL", "Zoho", "Accenture", "IBM"]
    else:
        courses = ["CSE", "ECE", "EEE", "Mechanical", "Civil", "IT"]
        fees_range = "₹80K – ₹1.5L / year"
        entrance_exams = "EAMCET / KCET / TANCET"
        affiliation = "Anna University / JNTUH / VTU"
        approved_by = "AICTE, NAAC B+"
        avg_package = "₹4 – 7 LPA"
        highest_package = "₹18 LPA+"
        top_recruiters = ["TCS", "Infosys", "Wipro", "Cognizant", "Tech Mahindra", "HCL"]

    # About text
    about_map = {
        "Tamil Nadu": f"{name} is one of the well-known engineering institutions in Tamil Nadu, located in {location}. "
                      f"Affiliated to Anna University and approved by AICTE, it has built a strong reputation for "
                      f"technical education and industry-ready graduates.",
        "Telangana": f"{name} is a prominent engineering college in Hyderabad, Telangana, located in {location}. "
                     f"Affiliated to JNTUH and approved by AICTE, it is known for its strong placement record "
                     f"and active industry connections.",
        "Karnataka": f"{name} is a leading engineering institution in Karnataka, located in {location}. "
                     f"Affiliated to VTU (or autonomous) and approved by AICTE, it is recognized for its "
                     f"quality education, research culture, and strong alumni network.",
    }
    about = about_map.get(state, f"{name} is a reputed engineering college located in {location}, {state}.")

    # Override about for well-known colleges
    known_about = {
        "NIT Tiruchirappalli": "NIT Trichy is one of India's top NITs, consistently ranked among the best engineering colleges. Known for its rigorous academics, vibrant campus life, and exceptional placement record, it attracts students from across the country.",
        "BITS Pilani – Hyderabad Campus": "BITS Pilani Hyderabad is a premier autonomous institution known for its Practice School program, flexible curriculum, and strong industry ties. It consistently produces top engineers placed at global tech giants.",
        "Manipal Institute of Technology (MIT)": "MIT Manipal is one of India's most prestigious private engineering colleges. Known for its international exposure, state-of-the-art labs, and a massive alumni network spanning 100+ countries.",
        "RV College of Engineering (RVCE)": "RVCE Bengaluru is one of Karnataka's top engineering colleges, known for its strong CSE and ECE departments, excellent placement record, and close ties with Bengaluru's tech industry.",
        "PES University": "PES University is a top-ranked private university in Bengaluru, known for its innovation-driven curriculum, strong startup culture, and excellent placements in top tech companies.",
        "VIT Vellore": "VIT Vellore is one of India's most popular private engineering universities, known for its international collaborations, diverse student community, and strong placement record with 400+ companies visiting annually.",
    }
    about = known_about.get(name, about)

    # Why choose — use NIRF rank label when available
    if nirf_rank:
        rank_label = f"NIRF 2024 Rank #{nirf_rank}" if isinstance(nirf_rank, int) else f"NIRF 2024 Rank Band {nirf_rank}"
    else:
        rank_label = f"Internal Rank #{internal_ranking}"

    if tier == "premier":
        why_choose = [
            f"{rank_label} — among the best engineering colleges in India",
            "World-class faculty with PhDs from top global universities",
            "Strong research culture with funded projects and publications",
            "Exceptional placement record with top global companies",
            "Vibrant campus with 100+ clubs, fests, and hackathons",
        ]
    elif tier == "top":
        why_choose = [
            f"{rank_label} — one of the top colleges in {state}",
            "Experienced faculty with strong industry connections",
            f"Placement rate of {placement_pct}% — above state average",
            "Active technical clubs, coding competitions, and cultural fests",
            "Well-equipped labs and modern infrastructure",
        ]
    else:
        why_choose = [
            f"{rank_label} in the region with growing reputation",
            f"Solid placement rate of {placement_pct}%",
            "Affordable fees with scholarship opportunities",
            "Industry-oriented curriculum with internship support",
            "Supportive faculty and active student community",
        ]

    # Campus life
    campus_map = {
        "Tamil Nadu": f"The campus offers a lively student experience with technical fests, cultural events, and sports tournaments. Students have access to well-stocked libraries, modern computer labs, and hostel facilities. The college is well-connected to {location.split(',')[0] if ',' in location else location} city.",
        "Telangana": f"Located in Hyderabad, the campus benefits from proximity to one of India's top IT hubs. Students enjoy hackathons, industry visits, and internship opportunities with nearby tech companies. Hostel and transport facilities are available.",
        "Karnataka": f"The campus is known for its green environment and active student life. With Bengaluru's tech ecosystem nearby, students get frequent exposure to startups, MNCs, and industry events. Hostel, sports, and cultural facilities are well-maintained.",
    }
    campus_life = campus_map.get(state, f"The campus offers a well-rounded student experience with technical clubs, cultural events, and sports facilities in {location}.")

    # Tips for 12th graders
    nirf_tip = f"This college holds {rank_label} — a strong indicator of academic quality." if nirf_rank else f"Check NIRF rankings at nirfindia.org for the latest national ranking of this college."
    tips = [
        f"Prepare for {entrance_exams} — these are the primary entrance exams for admission.",
        f"Annual fees are approximately {fees_range} — check for merit scholarships to reduce costs.",
        "CSE and AI/ML branches have the highest placement demand — choose based on your interest.",
        "Visit the campus during open days or contact the admissions office before applying.",
        nirf_tip,
    ]

    return {
        "about": about,
        "why_choose": why_choose,
        "courses": courses,
        "campus_life": campus_life,
        "avg_package": avg_package,
        "highest_package": highest_package,
        "top_recruiters": top_recruiters,
        "fees_range": fees_range,
        "entrance_exams": entrance_exams,
        "affiliation": affiliation,
        "approved_by": approved_by,
        "tips_for_students": tips,
    }


@app.get("/college/{ranking}", response_class=HTMLResponse)
async def college_detail(request: Request, ranking: int):
    is_admin = is_logged_in(request)
    is_user = request.session.get("user_logged_in") is True
    if not is_admin and not is_user:
        return RedirectResponse("/login", status_code=302)
    college = col.find_one({"ranking": ranking}, {"_id": 0})
    if not college:
        raise HTTPException(status_code=404, detail="College not found")
    graduated = college.get("graduated_students") or 0
    placed = college.get("placed_students") or 0
    placement_pct = round((placed / graduated * 100), 1) if graduated else 0
    info = build_college_info(college, placement_pct)
    # pass back_url so the template can link back correctly
    back_url = "/admin" if is_admin else "/colleges"
    return templates.TemplateResponse(request, "detail.html", {
        "college": college,
        "placement_pct": placement_pct,
        "info": info,
        "back_url": back_url,
        "is_admin": is_admin,
    })


# ── Admin login ──────────────────────────────────────────────────

@app.get("/admin/login", response_class=HTMLResponse)
async def admin_login_page(request: Request):
    if is_logged_in(request):
        return RedirectResponse("/admin", status_code=302)
    return templates.TemplateResponse(request, "admin/login.html", {"error": None})


@app.post("/admin/login", response_class=HTMLResponse)
async def admin_login(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
):
    if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
        request.session["admin_logged_in"] = True
        return RedirectResponse("/admin", status_code=303)
    return templates.TemplateResponse(request, "admin/login.html", {
        "error": "Invalid username or password.",
    })


@app.get("/admin/logout")
async def admin_logout(request: Request):
    request.session.clear()
    return RedirectResponse("/admin/login", status_code=302)


# ── Admin dashboard ──────────────────────────────────────────────

@app.get("/admin", response_class=HTMLResponse)
async def admin_dashboard(request: Request, state: str = "", search: str = "", page: int = 1):
    if not is_logged_in(request):
        return RedirectResponse("/admin/login", status_code=302)

    query = {}
    if state:
        query["state"] = state
    if search:
        query["college_name"] = {"$regex": search, "$options": "i"}

    total = col.count_documents(query)
    total_pages = max(1, math.ceil(total / PAGE_SIZE))
    page = max(1, min(page, total_pages))

    colleges = list(
        col.find(query)
        .sort("ranking", 1)
        .skip((page - 1) * PAGE_SIZE)
        .limit(PAGE_SIZE)
    )
    for c in colleges:
        c["_id"] = str(c["_id"])

    states = sorted(col.distinct("state"))

    total_students_cur = list(col.aggregate([
        {"$group": {"_id": None, "s": {"$sum": "$graduated_students"}}}
    ]))
    total_placed_cur = list(col.aggregate([
        {"$group": {"_id": None, "s": {"$sum": "$placed_students"}}}
    ]))

    stats = {
        "total_colleges": col.count_documents({}),
        "total_students": total_students_cur[0]["s"] if total_students_cur else 0,
        "total_placed": total_placed_cur[0]["s"] if total_placed_cur else 0,
        "by_state": list(col.aggregate([
            {"$group": {"_id": "$state", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}},
        ])),
    }

    return templates.TemplateResponse(request, "admin/dashboard.html", {
        "colleges": colleges,
        "states": states,
        "selected_state": state,
        "search": search,
        "page": page,
        "total_pages": total_pages,
        "total": total,
        "stats": stats,
    })


@app.get("/admin/college/{id}/edit", response_class=HTMLResponse)
async def admin_edit_form(request: Request, id: str):
    if not is_logged_in(request):
        return RedirectResponse("/admin/login", status_code=302)
    college = col.find_one({"_id": ObjectId(id)})
    if not college:
        raise HTTPException(status_code=404)
    college["_id"] = str(college["_id"])
    return templates.TemplateResponse(request, "admin/edit.html", {"college": college})


@app.post("/admin/college/{id}/edit")
async def admin_edit_save(
    request: Request,
    id: str,
    college_name: str = Form(...),
    location: str = Form(...),
    ranking: str = Form(""),
    contact_info: str = Form(""),
    linkedin: str = Form(""),
    website_link: str = Form(""),
    graduated_students: str = Form(""),
    placed_students: str = Form(""),
    students_working_abroad: str = Form(""),
    state: str = Form(...),
):
    if not is_logged_in(request):
        return RedirectResponse("/admin/login", status_code=302)

    def to_int(v):
        try:
            return int(str(v).strip())
        except (ValueError, TypeError):
            return None

    # Parse departments from form
    form_data = await request.form()

    departments = []
    i = 0
    while f"dept_name_{i}" in form_data:
        name = form_data.get(f"dept_name_{i}", "").strip()
        if name:
            # top placements: up to 3 per dept
            top_placements = []
            for j in range(3):
                sname = form_data.get(f"dept_{i}_tp_{j}_student", "").strip()
                company = form_data.get(f"dept_{i}_tp_{j}_company", "").strip()
                package = form_data.get(f"dept_{i}_tp_{j}_package", "").strip()
                if sname:
                    top_placements.append({
                        "student_name": sname,
                        "company": company or None,
                        "package": package or None,
                    })
            departments.append({
                "name": name,
                "hod": form_data.get(f"dept_hod_{i}", "").strip() or None,
                "students_count": to_int(form_data.get(f"dept_students_{i}", "")),
                "placement_count_2025": to_int(form_data.get(f"dept_placed_{i}", "")),
                "top_placements": top_placements,
            })
        i += 1

    # Parse alumni: alumni_{category}_{index}_{field}
    alumni_cats = ["entrepreneurs", "researchers", "managers", "senior_engineers"]
    notable_alumni = {}
    for cat in alumni_cats:
        entries = []
        for j in range(3):
            name = form_data.get(f"alumni_{cat}_{j}_name", "").strip()
            li = form_data.get(f"alumni_{cat}_{j}_linkedin", "").strip()
            if name:
                entries.append({"name": name, "linkedin": li or None})
        notable_alumni[cat] = entries

    col.update_one({"_id": ObjectId(id)}, {"$set": {
        "college_name": college_name,
        "location": location,
        "ranking": to_int(ranking),
        "contact_info": contact_info or None,
        "linkedin": linkedin or None,
        "website_link": website_link or None,
        "graduated_students": to_int(graduated_students),
        "placed_students": to_int(placed_students),
        "students_working_abroad": to_int(students_working_abroad),
        "state": state,
        "departments": departments,
        "notable_alumni": notable_alumni,
    }})
    return RedirectResponse("/admin", status_code=303)


@app.post("/admin/college/{id}/delete")
async def admin_delete(request: Request, id: str):
    if not is_logged_in(request):
        return RedirectResponse("/admin/login", status_code=302)
    col.delete_one({"_id": ObjectId(id)})
    return RedirectResponse("/admin", status_code=303)


@app.post("/admin/college/{id}/section/{section}")
async def admin_section_save(request: Request, id: str, section: str):
    if not is_logged_in(request):
        return JSONResponse({"detail": "Unauthorized"}, status_code=401)
    body = await request.json()

    def to_int(v):
        try: return int(str(v).strip())
        except (ValueError, TypeError): return None

    if section == "basic":
        col.update_one({"_id": ObjectId(id)}, {"$set": {
            "college_name":            body.get("college_name", ""),
            "state":                   body.get("state", ""),
            "location":                body.get("location") or None,
            "ranking":                 to_int(body.get("ranking")),
            "contact_info":            body.get("contact_info") or None,
            "linkedin":                body.get("linkedin") or None,
            "website_link":            body.get("website_link") or None,
            "status":                  body.get("status", "active"),
            "graduated_students":      to_int(body.get("graduated_students")),
            "placed_students":         to_int(body.get("placed_students")),
            "students_working_abroad": to_int(body.get("students_working_abroad")),
        }})
    elif section == "departments":
        col.update_one({"_id": ObjectId(id)}, {"$set": {
            "departments": body.get("departments", []),
        }})
    elif section == "alumni":
        col.update_one({"_id": ObjectId(id)}, {"$set": {
            "notable_alumni": body.get("notable_alumni", {}),
        }})
    else:
        return JSONResponse({"detail": "Unknown section"}, status_code=400)

    return JSONResponse({"message": "Saved successfully"})


@app.get("/admin/users", response_class=HTMLResponse)
async def admin_users(request: Request):
    if not is_logged_in(request):
        return RedirectResponse("/admin/login", status_code=302)
    users = list(db["users"].find({}, {"password": 0}))
    for u in users:
        u["_id"] = str(u["_id"])
        u.setdefault("favorites", [])
    admin_count = sum(1 for u in users if u.get("role") == "admin")
    return templates.TemplateResponse(request, "admin/users.html", {
        "users": users,
        "total": len(users),
        "admin_count": admin_count,
    })


# ── User register / login (HTML) ─────────────────────────────────

@app.get("/register", response_class=HTMLResponse)
async def register_page(request: Request):
    return templates.TemplateResponse(request, "admin/register.html", {"error": None, "success": None, "form": {}})


@app.post("/register", response_class=HTMLResponse)
async def register_submit(
    request: Request,
    name: str = Form(...),
    email: str = Form(...),
    phone: str = Form(...),
    username: str = Form(...),
    password: str = Form(...),
):
    from auth_utils import hash_password
    form = {"name": name, "email": email, "phone": phone, "username": username}
    if db["users"].find_one({"username": username}):
        return templates.TemplateResponse(request, "admin/register.html", {
            "error": "Username already taken.", "success": None, "form": form,
        })
    if len(password) < 6:
        return templates.TemplateResponse(request, "admin/register.html", {
            "error": "Password must be at least 6 characters.", "success": None, "form": form,
        })
    db["users"].insert_one({
        "username": username,
        "name": name,
        "email": email,
        "phone": phone,
        "password": hash_password(password),
        "role": "user",
        "favorites": [],
    })
    return templates.TemplateResponse(request, "admin/register.html", {
        "error": None,
        "success": "Account created! You can now sign in.",
        "form": {},
    })


@app.get("/login", response_class=HTMLResponse)
async def user_login_page(request: Request):
    if request.session.get("user_logged_in"):
        return RedirectResponse("/colleges", status_code=302)
    return templates.TemplateResponse(request, "admin/user_login.html", {"error": None})


@app.post("/login", response_class=HTMLResponse)
async def user_login_submit(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
):
    from auth_utils import verify_password
    user = db["users"].find_one({"username": username})
    if not user or not verify_password(password, user["password"]):
        return templates.TemplateResponse(request, "admin/user_login.html", {
            "error": "Invalid username or password.",
        })
    request.session["user_logged_in"] = True
    request.session["user"] = username
    request.session["role"] = user["role"]
    return RedirectResponse("/colleges", status_code=303)


@app.get("/user/logout")
async def user_logout(request: Request):
    request.session.pop("user_logged_in", None)
    request.session.pop("user", None)
    request.session.pop("role", None)
    return RedirectResponse("/login", status_code=302)


# ── User colleges page ───────────────────────────────────────────

def require_user_session(request: Request):
    if not request.session.get("user_logged_in"):
        raise HTTPException(status_code=302, headers={"Location": "/login"})
    return request.session["user"]


@app.get("/colleges", response_class=HTMLResponse)
async def user_colleges(request: Request, page: int = 1, state: str = "", search: str = ""):
    if not request.session.get("user_logged_in"):
        return RedirectResponse("/login", status_code=302)
    username = request.session["user"]

    query = {}
    if state:
        query["state"] = state
    if search:
        query["college_name"] = {"$regex": search, "$options": "i"}

    total = col.count_documents(query)
    total_pages = max(1, math.ceil(total / PAGE_SIZE))
    page = max(1, min(page, total_pages))

    colleges_list = list(
        col.find(query, {"_id": 0})
        .sort("ranking", 1)
        .skip((page - 1) * PAGE_SIZE)
        .limit(PAGE_SIZE)
    )
    states = sorted(col.distinct("state"))
    user_doc = db["users"].find_one({"username": username}, {"favorites": 1})
    favorites = user_doc.get("favorites", []) if user_doc else []

    return templates.TemplateResponse(request, "colleges.html", {
        "colleges": colleges_list,
        "states": states,
        "selected_state": state,
        "search": search,
        "page": page,
        "total_pages": total_pages,
        "total": total,
        "favorites": favorites,
        "username": username,
    })


# ── User favorites (session-based JSON endpoints) ────────────────

from fastapi.responses import JSONResponse

@app.post("/user/favorites")
async def user_add_favorite(request: Request):
    if not request.session.get("user_logged_in"):
        return JSONResponse({"detail": "Not logged in"}, status_code=401)
    username = request.session["user"]
    body = await request.json()
    ranking = body.get("college_ranking")
    if not ranking:
        return JSONResponse({"detail": "college_ranking required"}, status_code=400)

    user_doc = db["users"].find_one({"username": username}, {"favorites": 1})
    favorites = user_doc.get("favorites", []) if user_doc else []

    if ranking in favorites:
        return JSONResponse({"detail": "Already in favorites"}, status_code=400)
    if len(favorites) >= 5:
        return JSONResponse({"detail": "Favorites limit reached (max 5)"}, status_code=400)
    if not col.find_one({"ranking": ranking}):
        return JSONResponse({"detail": "College not found"}, status_code=404)

    db["users"].update_one({"username": username}, {"$push": {"favorites": ranking}})
    return JSONResponse({"message": "Added to favorites"})


@app.delete("/user/favorites/{ranking}")
async def user_remove_favorite(ranking: int, request: Request):
    if not request.session.get("user_logged_in"):
        return JSONResponse({"detail": "Not logged in"}, status_code=401)
    username = request.session["user"]
    result = db["users"].update_one({"username": username}, {"$pull": {"favorites": ranking}})
    if result.modified_count == 0:
        return JSONResponse({"detail": "Not in favorites"}, status_code=404)
    return JSONResponse({"message": "Removed from favorites"})


@app.get("/my-favorites", response_class=HTMLResponse)
async def my_favorites(request: Request):
    if not request.session.get("user_logged_in"):
        return RedirectResponse("/login", status_code=302)
    username = request.session["user"]
    user_doc = db["users"].find_one({"username": username}, {"favorites": 1})
    fav_rankings = user_doc.get("favorites", []) if user_doc else []
    fav_colleges = list(col.find({"ranking": {"$in": fav_rankings}}, {"_id": 0}))
    # preserve user's order
    order = {r: i for i, r in enumerate(fav_rankings)}
    fav_colleges.sort(key=lambda c: order.get(c["ranking"], 99))
    return templates.TemplateResponse(request, "my_favorites.html", {
        "colleges": fav_colleges,
        "username": username,
        "total": len(fav_colleges),
    })


# ── Forgot password ──────────────────────────────────────────────

@app.get("/forgot-password", response_class=HTMLResponse)
async def forgot_password_page(request: Request):
    return templates.TemplateResponse(request, "admin/forgot_password.html", {
        "error": None, "success": None, "form": {}
    })


@app.post("/forgot-password", response_class=HTMLResponse)
async def forgot_password_submit(
    request: Request,
    username: str = Form(...),
    phone: str = Form(...),
    new_password: str = Form(...),
):
    from auth_utils import hash_password
    form = {"username": username, "phone": phone}
    user = db["users"].find_one({"username": username, "phone": phone})
    if not user:
        return templates.TemplateResponse(request, "admin/forgot_password.html", {
            "error": "No account found with that username and phone number.",
            "success": None, "form": form,
        })
    if len(new_password) < 6:
        return templates.TemplateResponse(request, "admin/forgot_password.html", {
            "error": "Password must be at least 6 characters.",
            "success": None, "form": form,
        })
    db["users"].update_one({"username": username}, {"$set": {"password": hash_password(new_password)}})
    return templates.TemplateResponse(request, "admin/forgot_password.html", {
        "error": None,
        "success": "Password reset successfully. You can now sign in.",
        "form": {},
    })


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8013)
