# AI-Based Coding Performance and Skill Assessment System (v5 - Complete Edition)

A local FastAPI + Python AST + scikit-learn + SQLite + Chart.js coding performance & skill assessment platform.

## Complete Feature Set
1. **16 Curated Problems Across 3 Tiers (`problems.py` -> SQLite `problems` table):** 5 Beginner, 7 Intermediate, and 4 Advanced problems with difficulty filtering and reference solutions.
2. **Progressive 3-Tier Guided Hints (`GET /api/problems/{id}/hints`):** Step-by-step pedagogical hints (Data Structure Clue -> Edge-Case Reminder -> Step-by-Step Outline) before revealing full solutions.
3. **McCabe Cyclomatic Complexity & Maintainability Grade (`analyzer.py`):** Computes exact McCabe Cyclomatic Complexity ($M$) and assigns a Maintainability Grade (`A`–`F`) on every submission.
4. **Exam Integrity & Anti-Cheat Telemetry:** Tracks tab-switching (`visibilitychange`) and large clipboard paste events alongside AST structural peer similarity (`difflib.SequenceMatcher`).
5. **Custom Input Scratchpad & Reference Oracle (`POST /api/run-reference`):** Compare your program's output directly against the reference solution's expected output on custom test inputs.
6. **Side-by-Side Submission Diff & Replay Modal (`GET /api/submissions/{id}`):** Inspect any past attempt in Progress History side-by-side against the reference solution.
7. **Line-Level Weak Area Photos & Downloadable PNG Report Cards (`GET /api/submissions/{id}/report.png`).**
8. **Adaptive Next-Problem Recommender, Class Leaderboard, Instructor Problem Bank, Explainable Random Forest & CSV Dataset Export.**

## Run on Windows
1. Extract `AI_Coding_Performance_Skill_Assessment_v5.zip`.
2. Double-click `start.bat` and open `http://127.0.0.1:8000`.
