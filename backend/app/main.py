
import json
import io
from datetime import datetime, timezone

from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import desc
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment

from .config import CORS_ORIGINS, API_PREFIX
from .database import Base, engine, get_db
from .models import User, Analysis
from .schemas import (
    RegisterInput,
    LoginInput,
    ProfileInput,
    AnalyzeInput,
    CompareInput,
)
from .security import (
    hash_password,
    verify_password,
    make_token,
    current_user,
    public_user,
)
from .github_service import analyze_repository, GitHubProblem


app = FastAPI(
    title="InfraScope API",
    version="1.0.0",
    description=(
        "Open-source infrastructure repository "
        "maintenance indicator assessment"
    ),
)

# Allow both Vite ports and any additional origins configured in config.py.
configured_origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:5174",
    "http://127.0.0.1:5174",
]

if isinstance(CORS_ORIGINS, str):
    configured_origins.extend(
        origin.strip()
        for origin in CORS_ORIGINS.split(",")
        if origin.strip()
    )
else:
    configured_origins.extend(CORS_ORIGINS or [])

CORS_ORIGINS_FINAL = list(dict.fromkeys(configured_origins))

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS_FINAL,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)


def save_analysis(db, user, result):
    row = Analysis(
        user_id=user.id,
        repo_url=result["repo_url"],
        repo_full_name=result["repo_full_name"],
        stars=result["stars"],
        forks=result["forks"],
        issues_count=result["issues_count"],
        contributors_count=result["contributors_count"],
        active_commit_authors=result["active_commit_authors"],
        top1_share=result["top1_share"],
        hhi=result["hhi"],
        releases_count=result["releases_count"],
        average_release_gap=result["average_release_gap"],
        description=result.get("description"),
        default_branch=result.get("default_branch"),
        language=result.get("language"),
        license_name=result.get("license_name"),
        payload_json=json.dumps(result),
    )
    db.add(row)
    db.commit()
    db.refresh(row)

    result["id"] = row.id
    result["created_at"] = (
        row.created_at.isoformat()
        if row.created_at
        else datetime.now(timezone.utc).isoformat()
    )
    return result


def row_result(row):
    try:
        extra = json.loads(row.payload_json or "{}")
    except (TypeError, ValueError):
        extra = {}

    result = {
        "id": row.id,
        "repo_url": row.repo_url,
        "repo_full_name": row.repo_full_name,
        "stars": row.stars,
        "forks": row.forks,
        "issues_count": row.issues_count,
        "contributors_count": row.contributors_count,
        "active_commit_authors": row.active_commit_authors,
        "top1_share": row.top1_share,
        "hhi": row.hhi,
        "releases_count": row.releases_count,
        "average_release_gap": row.average_release_gap,
        "description": row.description,
        "default_branch": row.default_branch,
        "language": row.language,
        "license_name": row.license_name,
        "created_at": (
            row.created_at.isoformat()
            if row.created_at
            else None
        ),
    }
    result.update({
        key: value
        for key, value in extra.items()
        if key not in result
    })
    return result


@app.get(f"{API_PREFIX}/project/objectives")
def project_objectives():
    """Expose the current CP1 O1/O2 scope without implying CP2 completion."""
    return {
        "project_title": "Cloud Infrastructure Sustainability Assessment for Adoption Decisions",
        "product_name": "InfraScope",
        "semester_scope": "CP1",
        "objectives": [
            {
                "id": "O1",
                "title": "Validate the problem and freeze the engineering contract",
                "status": "in_progress",
                "implemented": [
                    "The application explains the adoption-decision problem and scope.",
                    "Repository evidence limitations are disclosed in the interface and documentation.",
                ],
                "remaining": [
                    "Finalize the candidate repository catalogue with the guide.",
                    "Record acceptance criteria and review approval as project evidence.",
                ],
            },
            {
                "id": "O2",
                "title": "Build the reproducible reference and vertical slice",
                "status": "in_progress",
                "implemented": [
                    "Collects public repository metadata, contributor records, recent commit samples and release history.",
                    "Calculates contributor concentration indicators including top-contributor share and HHI.",
                    "Supports single-repository evidence export and side-by-side comparison export.",
                ],
                "remaining": [
                    "Run independent expected-result checks across the frozen candidate repository set.",
                    "Record collection limitations and rerun results in a clean environment.",
                ],
            },
        ],
    }


@app.get("/")
def root():
    return {
        "name": "InfraScope API",
        "status": "ok",
        "docs": "/docs",
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post(f"{API_PREFIX}/auth/register")
def register(body: RegisterInput, db: Session = Depends(get_db)):
    email = body.email.lower().strip()

    if db.query(User).filter(User.email == email).first():
        raise HTTPException(
            status_code=409,
            detail="An account with this email already exists. Please sign in.",
        )

    user = User(
        name=body.name.strip(),
        email=email,
        password_hash=hash_password(body.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    return {
        "access_token": make_token(user),
        "token_type": "bearer",
        "user": public_user(user),
    }


@app.post(f"{API_PREFIX}/auth/login")
def login(body: LoginInput, db: Session = Depends(get_db)):
    user = db.query(User).filter(
        User.email == body.email.lower().strip()
    ).first()

    if not user or not verify_password(
        body.password, user.password_hash
    ):
        raise HTTPException(
            status_code=401,
            detail="Email or password is incorrect.",
        )

    return {
        "access_token": make_token(user),
        "token_type": "bearer",
        "user": public_user(user),
    }


@app.get(f"{API_PREFIX}/auth/me")
def me(user: User = Depends(current_user)):
    return public_user(user)


@app.patch(f"{API_PREFIX}/auth/profile")
def profile(
    body: ProfileInput,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    user.name = body.name.strip()
    db.commit()
    db.refresh(user)
    return public_user(user)


@app.post(f"{API_PREFIX}/repositories/analyze")
def analyze(
    body: AnalyzeInput,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    try:
        result = analyze_repository(body.repository_url)
    except GitHubProblem as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception:
        raise HTTPException(
            status_code=502,
            detail=(
                "Unable to reach GitHub right now. "
                "Check your internet connection and try again."
            ),
        )

    return save_analysis(db, user, result)


@app.post(f"{API_PREFIX}/repositories/compare")
def compare(
    body: CompareInput,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    normalized = []
    for url in body.repositories:
        url = url.strip()
        if url and url not in normalized:
            normalized.append(url)

    if len(normalized) < 2:
        raise HTTPException(
            status_code=422,
            detail="Provide at least two different repository URLs.",
        )

    results = []
    for url in normalized:
        try:
            result = analyze_repository(url)
        except GitHubProblem as exc:
            raise HTTPException(
                status_code=400,
                detail=f"Could not analyze {url}: {exc}",
            )
        results.append(save_analysis(db, user, result))

    return {
        "results": results,
        "count": len(results),
        "limitations": [
            "Comparison is descriptive and does not rank repositories as safe or unsafe.",
            "Commit authors are sampled from recent commits.",
        ],
    }


@app.post(f"{API_PREFIX}/repositories/compare/export")
def export_comparison(
    body: dict,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    """Export selected, user-owned analysis records in a side-by-side workbook."""
    raw_ids = body.get("analysis_ids", [])
    if not isinstance(raw_ids, list) or len(raw_ids) < 2 or len(raw_ids) > 5:
        raise HTTPException(status_code=422, detail="Provide 2 to 5 analysis IDs from a completed comparison.")
    try:
        ids = [int(value) for value in raw_ids]
    except (TypeError, ValueError):
        raise HTTPException(status_code=422, detail="Analysis IDs must be integers.")

    rows_by_id = {
        row.id: row
        for row in db.query(Analysis).filter(
            Analysis.user_id == user.id,
            Analysis.id.in_(ids),
        ).all()
    }
    if len(rows_by_id) != len(set(ids)):
        raise HTTPException(status_code=404, detail="One or more analysis records were not found for this account.")

    results = [row_result(rows_by_id[analysis_id]) for analysis_id in ids]
    workbook = Workbook()
    ws = workbook.active
    ws.title = "Side-by-side comparison"
    ws.append(["Metric"] + [item.get("repo_full_name") or "Repository" for item in results])
    metrics = [
        ("Repository URL", "repo_url"),
        ("Stars (popularity context only)", "stars"),
        ("Forks (popularity context only)", "forks"),
        ("Open issues", "issues_count"),
        ("Contributors observed", "contributors_count"),
        ("Sampled commit authors", "active_commit_authors"),
        ("Sampled commit count", "commit_sample_size"),
        ("Top contributor share", "top1_share"),
        ("HHI concentration", "hhi"),
        ("Releases observed", "releases_count"),
        ("Average release gap (days)", "average_release_gap"),
        ("Latest release age (days)", "latest_release_age_days"),
        ("O2 reference score / 100 (provisional)", "sustainability_score"),
        ("Score method", "score_method"),
        ("Primary language", "language"),
        ("License", "license_name"),
        ("Default branch", "default_branch"),
        ("Analysed at", "created_at"),
    ]
    for label, key in metrics:
        ws.append([label] + [
            ("Not available" if item.get(key) is None else item.get(key))
            for item in results
        ])
    ws.freeze_panes = "B2"
    ws.column_dimensions["A"].width = 38
    for column_index in range(2, len(results) + 2):
        ws.column_dimensions[ws.cell(1, column_index).column_letter].width = 32
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="315FA8")
    for row in ws.iter_rows(min_row=2):
        row[0].font = Font(bold=True, color="263B5C")
        for cell in row[1:]:
            cell.alignment = Alignment(wrap_text=True, vertical="top")
    output = io.BytesIO()
    workbook.save(output)
    output.seek(0)
    filename = "InfraScope_Repository_Comparison.xlsx"
    return StreamingResponse(
        output,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@app.get(f"{API_PREFIX}/history")
def history(
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(Analysis)
        .filter(Analysis.user_id == user.id)
        .order_by(desc(Analysis.created_at), desc(Analysis.id))
        .limit(500)
        .all()
    )
    return [row_result(row) for row in rows]


@app.get(f"{API_PREFIX}/history/{{analysis_id}}")
def get_history(
    analysis_id: int,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    row = db.query(Analysis).filter(
        Analysis.id == analysis_id,
        Analysis.user_id == user.id,
    ).first()

    if not row:
        raise HTTPException(status_code=404, detail="Analysis not found.")

    return row_result(row)


@app.delete(f"{API_PREFIX}/history/{{analysis_id}}")
def delete_history(
    analysis_id: int,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    row = db.query(Analysis).filter(
        Analysis.id == analysis_id,
        Analysis.user_id == user.id,
    ).first()

    if not row:
        raise HTTPException(status_code=404, detail="Analysis not found.")

    db.delete(row)
    db.commit()
    return {"deleted": True, "id": analysis_id}


@app.get(f"{API_PREFIX}/repositories/{{analysis_id}}/export")
def export_analysis(
    analysis_id: int,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    row = db.query(Analysis).filter(
        Analysis.id == analysis_id,
        Analysis.user_id == user.id,
    ).first()

    if not row:
        raise HTTPException(status_code=404, detail="Analysis not found.")

    result = row_result(row)
    workbook = Workbook()
    ws = workbook.active
    ws.title = "Repository Summary"

    ws.append(["InfraScope Repository Assessment"])
    ws.append(["Metric", "Value"])

    fields = [
        ("Repository", result.get("repo_full_name")),
        ("Repository URL", result.get("repo_url")),
        ("Description", result.get("description")),
        ("Stars (popularity context only)", result.get("stars")),
        ("Sustainability indicator score (heuristic, 0-100)", result.get("sustainability_score")),
        ("Continuity signal band (not validated prediction)", result.get("continuity_band")),
        ("Latest release age (days)", result.get("latest_release_age_days")),
        ("Score method", result.get("score_method")),
        ("Forks", result.get("forks")),
        ("Open issues and PRs count as reported by GitHub", result.get("issues_count")),
        ("Contributors endpoint count", result.get("contributors_count")),
        ("Sampled commit authors", result.get("active_commit_authors")),
        ("Sampled commit count", result.get("commit_sample_size")),
        ("Top contributor share", result.get("top1_share")),
        ("HHI concentration", result.get("hhi")),
        ("Releases collected", result.get("releases_count")),
        ("Average release gap (days)", result.get("average_release_gap")),
        ("Primary language", result.get("language")),
        ("License", result.get("license_name")),
        ("Default branch", result.get("default_branch")),
        ("Analyzed at", result.get("created_at")),
    ]

    for field in fields:
        ws.append(list(field))

    ws.freeze_panes = "A3"
    ws.column_dimensions["A"].width = 42
    ws.column_dimensions["B"].width = 80

    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF", size=14)
        cell.fill = PatternFill("solid", fgColor="17324D")

    for cell in ws[2]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="236A73")

    components = workbook.create_sheet("Score Components")
    components.append(["Component", "Points"])
    for name, value in (result.get("score_components") or {}).items():
        components.append([name.replace("_", " "), value])
    for cell in components[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="236A73")
    components.column_dimensions["A"].width = 38
    components.column_dimensions["B"].width = 18
    components.append(["Method", result.get("score_method", "")])
    components.append(["Prediction status", result.get("prediction_status", "")])

    authors = workbook.create_sheet("Commit Author Sample")
    authors.append(["Author", "Sampled commits", "Share"])

    for author in result.get("commit_author_distribution", []):
        authors.append([
            author.get("author"),
            author.get("commits"),
            author.get("share"),
        ])

    for cell in authors[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="236A73")

    authors.column_dimensions["A"].width = 45
    authors.column_dimensions["B"].width = 22
    authors.column_dimensions["C"].width = 16

    releases = workbook.create_sheet("Release Dates")
    releases.append(["Release date (ISO 8601)"])

    for release_date in result.get("release_dates", []):
        releases.append([release_date])

    for cell in releases[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="236A73")

    limits = workbook.create_sheet("Limitations")
    limits.append(["Interpretation and limitations"])

    for limitation in result.get("limitations", []):
        limits.append([limitation])

    limits.column_dimensions["A"].width = 120

    for cell in limits[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="236A73")

    buffer = io.BytesIO()
    workbook.save(buffer)
    buffer.seek(0)

    filename = (
        result.get("repo_full_name", "repository")
        .replace("/", "_")
        .replace(" ", "_")
        + "_infrascope.xlsx"
    )

    return StreamingResponse(
        buffer,
        media_type=(
            "application/vnd.openxmlformats-officedocument."
            "spreadsheetml.sheet"
        ),
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"'
        },
    )
