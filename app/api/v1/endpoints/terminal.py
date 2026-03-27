"""Interactive terminal mode — interpret developer-themed commands."""

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.project import Project
from app.models.resume import ResumeData

router = APIRouter()


@router.post("/command")
async def execute_command(body: dict, db: AsyncSession = Depends(get_db)):
    raw = body.get("command", "").strip().lower()
    parts = raw.split()
    cmd = parts[0] if parts else ""

    handlers = {
        "help": _help,
        "about": _about,
        "skills": _skills,
        "projects": _projects,
        "experience": _experience,
        "contact": _contact,
        "resume": _resume,
        "clear": _clear,
        "whoami": _whoami,
        "ls": _ls,
        "cat": _cat,
    }

    handler = handlers.get(cmd)
    if handler is None:
        return {
            "output": f"Command not found: {cmd}. Type 'help' for available commands.",
            "type": "error",
        }
    return await handler(db, parts)


async def _help(db, parts):
    return {
        "output": (
            "Available commands:\n"
            "  help        — Show this help message\n"
            "  about       — About Yash Chougale\n"
            "  skills      — Technical skills\n"
            "  projects    — List all projects\n"
            "  experience  — Work experience\n"
            "  contact     — Contact information\n"
            "  resume      — Download resume link\n"
            "  whoami      — Current visitor info\n"
            "  ls          — List portfolio sections\n"
            "  cat <file>  — View section details\n"
            "  clear       — Clear terminal"
        ),
        "type": "success",
    }


async def _about(db, parts):
    result = await db.execute(select(ResumeData).where(ResumeData.is_active == True).limit(1))
    resume = result.scalar_one_or_none()
    if resume:
        return {
            "output": (
                f"╔══════════════════════════════════════╗\n"
                f"  {resume.full_name}\n"
                f"  {resume.title}\n"
                f"╚══════════════════════════════════════╝\n\n"
                f"{resume.summary}"
            ),
            "type": "success",
        }
    return {"output": "Yash Chougale — Software Engineer / Full Stack Developer", "type": "success"}


async def _skills(db, parts):
    result = await db.execute(select(ResumeData).where(ResumeData.is_active == True).limit(1))
    resume = result.scalar_one_or_none()
    if resume and resume.skills:
        lines = []
        for category, items in resume.skills.items():
            if isinstance(items, list):
                lines.append(f"  {category}: {', '.join(items)}")
            else:
                lines.append(f"  {category}: {items}")
        return {"output": "Technical Skills:\n" + "\n".join(lines), "type": "success"}
    return {"output": "Skills: Java, Spring Boot, React.js, Python, FastAPI, AWS", "type": "success"}


async def _projects(db, parts):
    result = await db.execute(select(Project).order_by(Project.display_order))
    projects = result.scalars().all()
    if not projects:
        return {"output": "No projects found.", "type": "info"}
    lines = []
    for i, p in enumerate(projects, 1):
        lines.append(f"  [{i}] {p.title}")
        lines.append(f"      {p.short_description}")
        lines.append(f"      Tech: {', '.join(p.tech_stack[:5])}")
        lines.append("")
    return {"output": "Projects:\n\n" + "\n".join(lines), "type": "success"}


async def _experience(db, parts):
    result = await db.execute(select(ResumeData).where(ResumeData.is_active == True).limit(1))
    resume = result.scalar_one_or_none()
    if resume and resume.experience:
        lines = []
        for exp in resume.experience:
            lines.append(f"  ▸ {exp.get('role', '')} @ {exp.get('company', '')}")
            lines.append(f"    {exp.get('duration', '')}")
            lines.append(f"    {exp.get('description', '')}")
            lines.append("")
        return {"output": "Experience:\n\n" + "\n".join(lines), "type": "success"}
    return {"output": "Run 'about' for profile overview.", "type": "info"}


async def _contact(db, parts):
    result = await db.execute(select(ResumeData).where(ResumeData.is_active == True).limit(1))
    resume = result.scalar_one_or_none()
    if resume and resume.contact_info:
        lines = [f"  {k}: {v}" for k, v in resume.contact_info.items()]
        return {"output": "Contact:\n" + "\n".join(lines), "type": "success"}
    return {"output": "Contact: yash@yashchougale.dev", "type": "success"}


async def _resume(db, parts):
    return {
        "output": "Download resume: GET /api/v1/resume\nOr visit the portfolio website.",
        "type": "success",
    }


async def _clear(db, parts):
    return {"output": "", "type": "clear"}


async def _whoami(db, parts):
    return {"output": "visitor@yash-portfolio ~ $", "type": "success"}


async def _ls(db, parts):
    return {
        "output": (
            "drwxr-xr-x  about/\n"
            "drwxr-xr-x  projects/\n"
            "drwxr-xr-x  blog/\n"
            "drwxr-xr-x  skills/\n"
            "-rw-r--r--  resume.pdf\n"
            "-rw-r--r--  contact.txt"
        ),
        "type": "success",
    }


async def _cat(db, parts):
    if len(parts) < 2:
        return {"output": "Usage: cat <filename>", "type": "error"}
    target = parts[1].replace("/", "").replace(".txt", "").replace(".pdf", "")
    mapping = {
        "about": _about,
        "skills": _skills,
        "contact": _contact,
        "resume": _resume,
    }
    handler = mapping.get(target)
    if handler:
        return await handler(db, parts)
    return {"output": f"cat: {parts[1]}: No such file", "type": "error"}