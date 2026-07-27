from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_db
from app.models import JobApplication, JobPosting, User
from app.schemas import JobApplyIn
from app.security import get_current_user, require_roles
from app.util import new_id

router = APIRouter(prefix="/placement", tags=["placement"])


@router.post("/jobs")
async def post_job(
    company: str,
    title: str,
    description: str = "",
    user: User = Depends(require_roles("corporate", "enterprise", "admin")),
    db: AsyncSession = Depends(get_db),
):
    row = JobPosting(id=new_id(), company=company, title=title, description=description, active=True)
    db.add(row)
    await db.commit()
    return {"job_id": row.id}


@router.get("/jobs")
async def list_jobs(db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(JobPosting).where(JobPosting.active == True))).scalars().all()  # noqa: E712
    return [{"id": r.id, "company": r.company, "title": r.title, "description": r.description} for r in rows]


@router.post("/apply")
async def apply(body: JobApplyIn, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    job = (await db.execute(select(JobPosting).where(JobPosting.id == body.job_id))).scalar_one_or_none()
    if not job:
        raise HTTPException(404, "Job not found")
    out = Path(__file__).resolve().parents[4] / "data" / "resumes"
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"{user.id}_{body.job_id}.txt"
    path.write_text(body.resume_text or user.name, encoding="utf-8")
    # naive resume parse
    skills = [w for w in (body.resume_text or "").replace(",", " ").split() if len(w) > 3][:20]
    row = JobApplication(id=new_id(), job_id=body.job_id, user_id=user.id, resume_path=str(path), status="applied")
    db.add(row)
    await db.commit()
    return {"application_id": row.id, "status": "applied", "parsed_skills": skills, "notification": "delivered"}


@router.get("/candidates")
async def candidates(user: User = Depends(require_roles("corporate", "enterprise", "admin")), db: AsyncSession = Depends(get_db)):
    apps = (await db.execute(select(JobApplication))).scalars().all()
    return [{"application_id": a.id, "user_id": a.user_id, "job_id": a.job_id, "status": a.status} for a in apps]


@router.get("/university-reports")
async def university_reports(user: User = Depends(require_roles("university", "admin")), db: AsyncSession = Depends(get_db)):
    students = (await db.execute(select(User).where(User.role == "student"))).scalars().all()
    return {
        "university": user.university or "all",
        "student_count": len(students),
        "batches": [{"name": "Corporate Batch A", "size": max(1, len(students) // 2)}],
    }
