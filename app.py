from contextlib import asynccontextmanager
from pathlib import Path
import csv
import io
import json
import re
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from analyzer import (
    analyze,
    weak_areas,
    recommendations,
    run_custom_stdin,
    check_ast_similarity,
    generate_progressive_hints,
    render_code_line_photo,
    render_assessment_report_png,
)
from database import (
    init_db,
    list_public_problems,
    fetch_problem_by_id,
    create_problem_record,
    save_submission,
    fetch_student_submissions,
    fetch_submission_detail,
    fetch_database_stats,
    fetch_peer_submissions_for_problem,
    recommend_next_problem,
    fetch_class_analytics,
    fetch_all_submissions_for_export,
    get_connection,
)
from ml import FEATURES, load_model, train_model

BASE = Path(__file__).parent
model = None
model_accuracy = None
model_sample_count = 0
model_importances = []


@asynccontextmanager
async def lifespan(app: FastAPI):
    global model, model_accuracy, model_sample_count, model_importances
    init_db()
    model, model_accuracy, model_sample_count, model_importances = load_model()
    yield


app = FastAPI(title="AI Coding Performance and Skill Assessment System", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=str(BASE / "static")), name="static")


class Submission(BaseModel):
    student_name: str = Field(default="Student", min_length=1, max_length=60)
    problem_id: str
    code: str = Field(min_length=1, max_length=20000)
    time_taken_sec: int | None = Field(default=None, ge=0, le=86400)
    tab_switches: int = Field(default=0, ge=0, le=500)
    large_pastes: int = Field(default=0, ge=0, le=500)
    hints_used: int = Field(default=0, ge=0, le=3)


class CustomRunRequest(BaseModel):
    code: str = Field(min_length=1, max_length=20000)
    custom_input: str = Field(default="", max_length=5000)


class ReferenceRunRequest(BaseModel):
    problem_id: str
    custom_input: str = Field(default="", max_length=5000)


class TestCaseItem(BaseModel):
    input: str
    expected: str


class NewProblemRequest(BaseModel):
    title: str = Field(min_length=3, max_length=120)
    difficulty: str = Field(default="Intermediate")
    topic: str = Field(min_length=2, max_length=80)
    description: str = Field(min_length=5, max_length=2000)
    input_hint: str = Field(default="", max_length=400)
    starter: str = Field(default="# Write your Python solution here\n", max_length=5000)
    solution: str = Field(min_length=3, max_length=10000)
    solution_explanation: str = Field(default="Reference implementation.", max_length=1000)
    tests: list[TestCaseItem] = Field(min_length=1, max_length=15)


@app.get("/")
def home():
    return FileResponse(BASE / "static" / "index.html")


@app.get("/api/problems")
def problems():
    return list_public_problems()


@app.post("/api/problems")
def add_problem(payload: NewProblemRequest):
    slug = re.sub(r"[^a-z0-9]+", "_", payload.title.lower()).strip("_")[:48] or "custom_problem"
    if fetch_problem_by_id(slug):
        slug = f"{slug}_{int(datetime.now().timestamp()) % 10000}"
    diff = payload.difficulty if payload.difficulty in {"Beginner", "Intermediate", "Advanced"} else "Intermediate"
    tests_list = [{"input": t.input if t.input.endswith("\n") else t.input + "\n", "expected": t.expected.strip()} for t in payload.tests]
    try:
        created = create_problem_record(
            problem_id=slug,
            title=payload.title.strip(),
            difficulty=diff,
            topic=payload.topic.strip(),
            description=payload.description.strip(),
            input_hint=payload.input_hint.strip() or "Provide input via stdin.",
            starter=payload.starter,
            solution=payload.solution,
            solution_explanation=payload.solution_explanation.strip(),
            tests=tests_list,
        )
        return {"status": "created", "problem": created}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.get("/api/problems/{problem_id}/hints")
def problem_hints(problem_id: str):
    problem = fetch_problem_by_id(problem_id)
    if not problem:
        raise HTTPException(status_code=404, detail="Problem not found")
    return {"id": problem["id"], "title": problem["title"], "hints": generate_progressive_hints(problem)}


@app.get("/api/problems/{problem_id}/solution")
def problem_solution(problem_id: str):
    problem = fetch_problem_by_id(problem_id)
    if not problem:
        raise HTTPException(status_code=404, detail="Problem not found")
    return {
        "id": problem["id"],
        "title": problem["title"],
        "difficulty": problem["difficulty"],
        "topic": problem["topic"],
        "solution": problem["solution"],
        "solution_explanation": problem["solution_explanation"],
    }


@app.post("/api/run-custom")
def run_custom(payload: CustomRunRequest):
    return run_custom_stdin(payload.code, payload.custom_input)


@app.post("/api/run-reference")
def run_reference(payload: ReferenceRunRequest):
    problem = fetch_problem_by_id(payload.problem_id)
    if not problem:
        raise HTTPException(status_code=404, detail="Problem not found")
    res = run_custom_stdin(problem["solution"], payload.custom_input)
    res["problem_title"] = problem["title"]
    return res


@app.get("/api/class-analytics")
def class_analytics():
    return fetch_class_analytics()


@app.get("/api/export-dataset.csv")
def export_dataset_csv():
    rows = fetch_all_submissions_for_export()
    output = io.StringIO()
    fieldnames = [
        "id", "student_name", "problem_id", "problem_title", "score",
        "skill_level", "confidence", "passed", "total_tests", *FEATURES,
        "weak_areas", "is_seed", "created_at"
    ]
    writer = csv.DictWriter(output, fieldnames=fieldnames)
    writer.writeheader()
    for r in rows:
        feats = json.loads(r.get("features") or "{}")
        flat = {
            "id": r["id"],
            "student_name": r["student_name"],
            "problem_id": r["problem_id"],
            "problem_title": r["problem_title"],
            "score": r["score"],
            "skill_level": r["skill_level"],
            "confidence": round(float(r["confidence"]), 4),
            "passed": r["passed"],
            "total_tests": r["total_tests"],
            "weak_areas": "; ".join(json.loads(r.get("weak_areas") or "[]")),
            "is_seed": r["is_seed"],
            "created_at": r["created_at"],
        }
        for feat in FEATURES:
            flat[feat] = feats.get(feat, 0)
        writer.writerow(flat)

    return Response(
        content=output.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="CodeSkill_ML_Dataset.csv"'},
    )


@app.get("/api/model-info")
def model_info():
    db_stats = fetch_database_stats()
    return {
        "model": "Random Forest Classifier",
        "demo_test_accuracy": round(model_accuracy * 100, 1) if model_accuracy is not None else None,
        "training_records": model_sample_count or db_stats["total_records"],
        "feature_importances": model_importances,
        "database": db_stats,
        "note": "Trained directly on real labeled Python submissions stored in SQLite (data/codeskill.db).",
        "features": FEATURES,
    }


@app.post("/api/retrain")
def retrain():
    global model, model_accuracy, model_sample_count, model_importances
    model, model_accuracy, model_sample_count, model_importances = train_model()
    return {
        "status": "retrained",
        "demo_test_accuracy": round(model_accuracy * 100, 1),
        "training_records": model_sample_count,
        "feature_importances": model_importances,
    }


@app.post("/api/submit")
def submit(payload: Submission):
    global model, model_accuracy, model_sample_count, model_importances
    problem = fetch_problem_by_id(payload.problem_id)
    if not problem:
        raise HTTPException(status_code=404, detail="Problem not found")
    if model is None:
        raise HTTPException(status_code=503, detail="ML model is not ready")

    result = analyze(payload.code, problem["tests"])
    peers = fetch_peer_submissions_for_problem(problem["id"], exclude_student=payload.student_name)
    similarity = check_ast_similarity(payload.code, peers)

    flags = []
    if payload.tab_switches > 0:
        flags.append(f"{payload.tab_switches} tab switch(es)")
    if payload.large_pastes > 0:
        flags.append(f"{payload.large_pastes} large paste event(s)")
    if similarity.get("flagged"):
        flags.append(f"{similarity['max_similarity']}% AST similarity")
    integrity_status = "Flagged: " + ", ".join(flags) if flags else "Clean"

    row = [result["features"].get(feature, 0) for feature in FEATURES]
    probabilities = model.predict_proba([row])[0]
    best_idx = int(probabilities.argmax())
    skill = "Beginner" if result.get("security_violations") else str(model.classes_[best_idx])
    confidence = 1.0 if result.get("security_violations") else float(probabilities[best_idx])
    weak = weak_areas(result)
    recs = recommendations(weak, problem["topic"])
    created = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")

    compact_highlights = [
        {k: v for k, v in h.items() if k != "photo_data_url"}
        for h in result["weak_line_highlights"]
    ]
    submission_id = save_submission(
        student_name=payload.student_name,
        problem_id=problem["id"],
        problem_title=problem["title"],
        code=payload.code,
        score=result["score"],
        skill_level=skill,
        confidence=confidence,
        passed=result["tests"]["passed"],
        total_tests=result["tests"]["total"],
        weak_areas_list=weak,
        highlights_list=compact_highlights,
        recommendations_list=recs,
        features_dict=result["features"],
        created_at=created,
        integrity_summary=integrity_status,
        hints_used=payload.hints_used,
    )

    next_problem = recommend_next_problem(payload.student_name, skill, weak)

    db_stats = fetch_database_stats()
    if db_stats["user_submissions"] > 0 and db_stats["user_submissions"] % 3 == 0:
        model, model_accuracy, model_sample_count, model_importances = train_model()

    return {
        "id": submission_id,
        "student_name": payload.student_name.strip() or "Student",
        "problem": problem["title"],
        "difficulty": problem["difficulty"],
        "topic": problem["topic"],
        "score": result["score"],
        "skill_level": skill,
        "confidence": round(confidence * 100, 1),
        "passed": result["tests"]["passed"],
        "total_tests": result["tests"]["total"],
        "runtime_ms": result["tests"]["runtime_ms"],
        "time_taken_sec": payload.time_taken_sec,
        "hints_used": payload.hints_used,
        "integrity": {
            "status": integrity_status,
            "clean": len(flags) == 0,
            "tab_switches": payload.tab_switches,
            "large_pastes": payload.large_pastes,
        },
        "test_details": result["tests"]["test_details"],
        "errors": result["tests"]["errors"],
        "static": result["static"],
        "security_violations": result.get("security_violations", []),
        "similarity": similarity,
        "next_problem": next_problem,
        "qualitative_feedback": result["qualitative_feedback"],
        "weak_areas": weak,
        "weak_line_highlights": result["weak_line_highlights"],
        "recommendations": recs,
        "solution": problem["solution"],
        "solution_explanation": problem["solution_explanation"],
        "created_at": created,
        "features": result["features"],
        "ml_notice": f"Predicted by Random Forest trained on {db_stats['total_records']} real database records.",
    }


@app.get("/api/submissions/{submission_id}")
def get_submission_detail(submission_id: int):
    item = fetch_submission_detail(submission_id)
    if not item:
        raise HTTPException(status_code=404, detail="Submission not found")
    return item


@app.get("/api/submissions/{submission_id}/report.png")
def download_submission_report(submission_id: int):
    init_db()
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM submissions WHERE id = ?", (submission_id,)).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Submission not found")
    item = dict(row)
    feats = json.loads(item["features"])
    runtime_score = feats.get("runtime_score", 0.9)
    est_ms = round((1.0 - runtime_score) * max(1, item["total_tests"]) * 1000, 1)
    stored_highlights = json.loads(item.get("weak_line_highlights") or "[]")
    rebuilt_highlights = []
    for h in stored_highlights:
        photo_url = render_code_line_photo(
            item.get("code", ""),
            h.get("line", 1),
            h.get("area", "Weak Area"),
            h.get("issue", ""),
            h.get("fix_tip", ""),
        )
        rebuilt_highlights.append({**h, "photo_data_url": photo_url})

    report_payload = {
        "student_name": item["student_name"],
        "problem": item["problem_title"],
        "created_at": item["created_at"],
        "score": item["score"],
        "skill_level": item["skill_level"],
        "confidence": round(float(item["confidence"]) * 100, 1),
        "passed": item["passed"],
        "total_tests": item["total_tests"],
        "runtime_ms": est_ms,
        "weak_areas": json.loads(item["weak_areas"]),
        "recommendations": json.loads(item["recommendations"]),
        "weak_line_highlights": rebuilt_highlights,
    }
    png_bytes = render_assessment_report_png(report_payload)
    filename = f"CodeSkill_Report_{item['student_name']}_Sub{submission_id}.png".replace(" ", "_")
    return Response(
        content=png_bytes,
        media_type="image/png",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@app.get("/api/dashboard")
def dashboard(student_name: str = "Student"):
    rows = fetch_student_submissions(student_name, limit=100)
    history = []
    for row in rows:
        history.append({
            "id": row["id"],
            "problem": row["problem_title"],
            "score": row["score"],
            "skill_level": row["skill_level"],
            "passed": row["passed"],
            "total_tests": row["total_tests"],
            "integrity_summary": row.get("integrity_summary", "Clean"),
            "created_at": row["created_at"],
            "weak_areas": json.loads(row["weak_areas"]),
        })
    latest = history[-1] if history else None
    latest_skill = latest["skill_level"] if latest else "Intermediate"
    latest_weak = latest["weak_areas"] if latest else []
    next_prob = recommend_next_problem(student_name, latest_skill, latest_weak)
    return {
        "student_name": student_name,
        "total_submissions": len(history),
        "average_score": round(sum(x["score"] for x in history) / len(history), 1) if history else 0,
        "latest": latest,
        "next_problem": next_prob,
        "history": history,
    }


@app.get("/api/history")
def history(student_name: str = "Student"):
    return dashboard(student_name)
