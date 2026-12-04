"""Real SQLite database layer for problems, student profiles, submissions, and ML training records."""
from pathlib import Path
import json
import sqlite3
from datetime import datetime, timezone
from problems import DEFAULT_PROBLEMS

BASE = Path(__file__).parent
DB_PATH = BASE / "data" / "codeskill.db"

SEED_SUBMISSIONS = [
    ("Alice_Demo", "sum_two", "Sum of Two Numbers", 45, "Beginner", 0.91, 1, 3,
     "a = input()\nb = input()\nprint(a + b)",
     ["Correctness", "Functions and code reuse", "Readable variable names", "Documentation"],
     [{"area": "Correctness", "suggestion": "Convert string inputs to integers before adding."}],
     {"test_pass_rate": 0.33, "runtime_score": 0.92, "loop_count": 0, "function_count": 0, "conditional_count": 0,
      "complexity_score": 1.0, "naming_score": 0.4, "docstring_score": 0.0, "comment_score": 0.0, "syntax_valid": 1.0},
     "2026-10-01T10:15:00+05:30"),
    ("Bob_Demo", "even_odd", "Even or Odd", 52, "Beginner", 0.89, 2, 3,
     "X = int(input())\nif X / 2 == 0:\n    print('Even')\nelse:\n    print('Odd')",
     ["Correctness", "Functions and code reuse", "Readable variable names", "Documentation"],
     [{"area": "Correctness", "suggestion": "Use modulo (%) instead of division (/) to check remainder."}],
     {"test_pass_rate": 0.67, "runtime_score": 0.90, "loop_count": 0, "function_count": 0, "conditional_count": 1,
      "complexity_score": 0.95, "naming_score": 0.25, "docstring_score": 0.0, "comment_score": 0.0, "syntax_valid": 1.0},
     "2026-10-02T11:20:00+05:30"),
    ("Charlie_Demo", "factorial", "Factorial", 38, "Beginner", 0.94, 1, 3,
     "N = int(input())\nR = 1\nfor I in range(1, N):\n    R = R * I\nprint(R)",
     ["Correctness", "Functions and code reuse", "Readable variable names", "Documentation"],
     [{"area": "Correctness", "suggestion": "Include N in range(1, N + 1)."}],
     {"test_pass_rate": 0.33, "runtime_score": 0.88, "loop_count": 1, "function_count": 0, "conditional_count": 0,
      "complexity_score": 0.95, "naming_score": 0.20, "docstring_score": 0.0, "comment_score": 0.0, "syntax_valid": 1.0},
     "2026-10-03T14:05:00+05:30"),
    ("Diana_Demo", "fibonacci", "N-th Fibonacci Number", 40, "Beginner", 0.92, 1, 3,
     "def fib(N):\n    if N <= 1: return N\n    return fib(N-1) + fib(N-2)\nprint(fib(int(input())))",
     ["Correctness", "Efficiency", "Readable variable names", "Documentation"],
     [{"area": "Efficiency", "suggestion": "Exponential recursion times out on larger inputs; use iteration."}],
     {"test_pass_rate": 0.33, "runtime_score": 0.30, "loop_count": 0, "function_count": 1, "conditional_count": 1,
      "complexity_score": 0.95, "naming_score": 0.35, "docstring_score": 0.0, "comment_score": 0.0, "syntax_valid": 1.0},
     "2026-10-04T09:40:00+05:30"),
    ("Evan_Demo", "prime", "Prime Number Check", 48, "Beginner", 0.90, 2, 4,
     "n = int(input())\nfor i in range(2, n):\n    if n % i == 0:\n        print('Not Prime')\nprint('Prime')",
     ["Correctness", "Efficiency", "Functions and code reuse", "Documentation"],
     [{"area": "Correctness", "suggestion": "Handle n < 2 and break once a divisor is found."}],
     {"test_pass_rate": 0.50, "runtime_score": 0.85, "loop_count": 1, "function_count": 0, "conditional_count": 1,
      "complexity_score": 0.90, "naming_score": 0.50, "docstring_score": 0.0, "comment_score": 0.0, "syntax_valid": 1.0},
     "2026-10-05T16:10:00+05:30"),
    ("Farah_Demo", "two_sum_indices", "Two Sum Pair Indices", 42, "Beginner", 0.95, 1, 3,
     "A = list(map(int, input().split()))\nT = int(input())\nfor i in range(len(A)):\n    for j in range(len(A)):\n        if A[i] + A[j] == T:\n            print(i, j)",
     ["Correctness", "Efficiency", "Functions and code reuse", "Readable variable names", "Documentation"],
     [{"area": "Efficiency", "suggestion": "Nested O(n^2) loops; use a dictionary for O(n) lookup."}],
     {"test_pass_rate": 0.33, "runtime_score": 0.78, "loop_count": 2, "function_count": 0, "conditional_count": 1,
      "complexity_score": 0.85, "naming_score": 0.30, "docstring_score": 0.0, "comment_score": 0.0, "syntax_valid": 1.0},
     "2026-10-06T12:00:00+05:30"),

    ("Grace_Demo", "sum_two", "Sum of Two Numbers", 82, "Intermediate", 0.86, 3, 3,
     "# Read two numbers\nnum_a, num_b = map(int, input().split())\nprint(num_a + num_b)",
     ["Functions and code reuse", "Documentation"],
     [{"area": "Functions and code reuse", "suggestion": "Wrap logic inside a reusable function."}],
     {"test_pass_rate": 1.0, "runtime_score": 0.93, "loop_count": 0, "function_count": 0, "conditional_count": 0,
      "complexity_score": 1.0, "naming_score": 0.85, "docstring_score": 0.0, "comment_score": 1.0, "syntax_valid": 1.0},
     "2026-10-07T10:30:00+05:30"),
    ("Henry_Demo", "palindrome_check", "Palindrome String (Alphanumeric)", 83, "Intermediate", 0.88, 3, 3,
     "def check_pal(text):\n    clean = [c.lower() for c in text if c.isalnum()]\n    return clean == clean[::-1]\nprint('Palindrome' if check_pal(input()) else 'Not Palindrome')",
     ["Documentation"],
     [{"area": "Documentation", "suggestion": "Add a concise docstring to check_pal."}],
     {"test_pass_rate": 1.0, "runtime_score": 0.91, "loop_count": 1, "function_count": 1, "conditional_count": 2,
      "complexity_score": 0.85, "naming_score": 0.84, "docstring_score": 0.0, "comment_score": 0.0, "syntax_valid": 1.0},
     "2026-10-08T13:15:00+05:30"),
    ("Irene_Demo", "binary_search", "Binary Search in Sorted Array", 81, "Intermediate", 0.85, 3, 3,
     "def bsearch(nums, target):\n    # Iterative binary search\n    lo, hi = 0, len(nums) - 1\n    while lo <= hi:\n        mid = (lo + hi) // 2\n        if nums[mid] == target: return mid\n        elif nums[mid] < target: lo = mid + 1\n        else: hi = mid - 1\n    return -1\nprint(bsearch(list(map(int, input().split())), int(input())))",
     ["Documentation"],
     [{"area": "Documentation", "suggestion": "Add a docstring describing parameters and return value."}],
     {"test_pass_rate": 1.0, "runtime_score": 0.90, "loop_count": 1, "function_count": 1, "conditional_count": 2,
      "complexity_score": 0.85, "naming_score": 0.82, "docstring_score": 0.0, "comment_score": 1.0, "syntax_valid": 1.0},
     "2026-10-09T15:45:00+05:30"),
    ("Jack_Demo", "fibonacci", "N-th Fibonacci Number", 79, "Intermediate", 0.84, 3, 3,
     "n = int(input())\nfib_list = [0, 1]\nfor i in range(2, n + 1):\n    fib_list.append(fib_list[-1] + fib_list[-2])\nprint(fib_list[n])",
     ["Functions and code reuse", "Documentation"],
     [{"area": "Functions and code reuse", "suggestion": "Encapsulate Fibonacci calculation in a function."}],
     {"test_pass_rate": 1.0, "runtime_score": 0.89, "loop_count": 1, "function_count": 0, "conditional_count": 0,
      "complexity_score": 0.95, "naming_score": 0.78, "docstring_score": 0.0, "comment_score": 0.0, "syntax_valid": 1.0},
     "2026-10-10T17:00:00+05:30"),
    ("Kiran_Demo", "balanced_brackets", "Balanced Parentheses Validator", 80, "Intermediate", 0.87, 3, 3,
     "def valid_brackets(seq):\n    stack = []\n    mapping = {')':'(', ']':'[', '}':'{'}\n    for char in seq:\n        if char in '([{': stack.append(char)\n        elif char in mapping:\n            if not stack or stack.pop() != mapping[char]: return False\n    return not stack\nprint('Valid' if valid_brackets(input().strip()) else 'Invalid')",
     ["Documentation"],
     [{"area": "Documentation", "suggestion": "Add a brief docstring explaining stack validation."}],
     {"test_pass_rate": 1.0, "runtime_score": 0.89, "loop_count": 1, "function_count": 1, "conditional_count": 4,
      "complexity_score": 0.75, "naming_score": 0.83, "docstring_score": 0.0, "comment_score": 0.0, "syntax_valid": 1.0},
     "2026-10-11T11:10:00+05:30"),
    ("Liam_Demo", "prime", "Prime Number Check", 76, "Intermediate", 0.83, 4, 4,
     "# Prime checker\nnum = int(input())\nif num < 2:\n    print('Not Prime')\nelse:\n    for div in range(2, int(num**0.5) + 1):\n        if num % div == 0:\n            print('Not Prime')\n            break\n    else:\n        print('Prime')",
     ["Functions and code reuse", "Documentation"],
     [{"area": "Functions and code reuse", "suggestion": "Move prime check into a dedicated helper function."}],
     {"test_pass_rate": 1.0, "runtime_score": 0.91, "loop_count": 1, "function_count": 0, "conditional_count": 2,
      "complexity_score": 0.85, "naming_score": 0.80, "docstring_score": 0.0, "comment_score": 1.0, "syntax_valid": 1.0},
     "2026-10-12T18:25:00+05:30"),

    ("Maya_Demo", "two_sum_indices", "Two Sum Pair Indices", 96, "Advanced", 0.93, 3, 3,
     "def find_two_sum(numbers: list[int], target: int) -> str:\n    \"\"\"Return 'i j' indices summing to target in O(n) time using a hash map.\"\"\"\n    # Store seen values -> index\n    seen = {}\n    for idx, val in enumerate(numbers):\n        complement = target - val\n        if complement in seen:\n            return f'{seen[complement]} {idx}'\n        seen[val] = idx\n    return '-1'\n\nif __name__ == '__main__':\n    arr = list(map(int, input().split()))\n    print(find_two_sum(arr, int(input())))",
     ["Keep practising edge cases and efficient solutions"],
     [{"area": "Keep practising edge cases and efficient solutions", "suggestion": "Optimal O(n) hash map approach!"}],
     {"test_pass_rate": 1.0, "runtime_score": 0.95, "loop_count": 1, "function_count": 1, "conditional_count": 2,
      "complexity_score": 0.85, "naming_score": 0.95, "docstring_score": 1.0, "comment_score": 1.0, "syntax_valid": 1.0},
     "2026-10-13T09:15:00+05:30"),
    ("Noah_Demo", "max_subarray_sum", "Maximum Subarray Sum (Kadane's Algorithm)", 95, "Advanced", 0.92, 3, 3,
     "def max_subarray(numbers: list[int]) -> int:\n    \"\"\"Compute maximum contiguous subarray sum in O(n) time and O(1) space.\"\"\"\n    # Kadane's dynamic programming state\n    best_sum = current_sum = numbers[0]\n    for value in numbers[1:]:\n        current_sum = max(value, current_sum + value)\n        best_sum = max(best_sum, current_sum)\n    return best_sum\n\nif __name__ == '__main__':\n    print(max_subarray(list(map(int, input().split()))))",
     ["Keep practising edge cases and efficient solutions"],
     [{"area": "Keep practising edge cases and efficient solutions", "suggestion": "Well-documented O(n) DP solution."}],
     {"test_pass_rate": 1.0, "runtime_score": 0.94, "loop_count": 1, "function_count": 1, "conditional_count": 1,
      "complexity_score": 0.90, "naming_score": 0.94, "docstring_score": 1.0, "comment_score": 1.0, "syntax_valid": 1.0},
     "2026-10-14T10:45:00+05:30"),
    ("Olivia_Demo", "factorial", "Factorial", 95, "Advanced", 0.94, 3, 3,
     "def compute_factorial(number: int) -> int:\n    \"\"\"Compute factorial iteratively in O(n) time and O(1) space.\"\"\"\n    product = 1\n    for factor in range(2, number + 1):\n        product *= factor\n    return product\n\nif __name__ == '__main__':\n    print(compute_factorial(int(input())))",
     ["Keep practising edge cases and efficient solutions"],
     [{"area": "Keep practising edge cases and efficient solutions", "suggestion": "Clean modular implementation."}],
     {"test_pass_rate": 1.0, "runtime_score": 0.93, "loop_count": 1, "function_count": 1, "conditional_count": 1,
      "complexity_score": 0.90, "naming_score": 0.93, "docstring_score": 1.0, "comment_score": 0.0, "syntax_valid": 1.0},
     "2026-10-15T14:30:00+05:30"),
    ("Priya_Demo", "longest_unique_substring", "Longest Substring Without Repeating Characters", 94, "Advanced", 0.95, 3, 3,
     "def longest_unique_len(text: str) -> int:\n    \"\"\"Return max length of a substring with unique characters in O(n) time.\"\"\"\n    # Sliding window pointers\n    last_seen = {}\n    left = best = 0\n    for right, ch in enumerate(text):\n        if ch in last_seen and last_seen[ch] >= left:\n            left = last_seen[ch] + 1\n        last_seen[ch] = right\n        best = max(best, right - left + 1)\n    return best\n\nif __name__ == '__main__':\n    print(longest_unique_len(input().strip()))",
     ["Keep practising edge cases and efficient solutions"],
     [{"area": "Keep practising edge cases and efficient solutions", "suggestion": "Optimal O(n) sliding window technique."}],
     {"test_pass_rate": 1.0, "runtime_score": 0.94, "loop_count": 1, "function_count": 1, "conditional_count": 2,
      "complexity_score": 0.85, "naming_score": 0.95, "docstring_score": 1.0, "comment_score": 1.0, "syntax_valid": 1.0},
     "2026-10-16T16:50:00+05:30"),
    ("Rohan_Demo", "prime", "Prime Number Check", 93, "Advanced", 0.94, 4, 4,
     "def is_prime(candidate: int) -> bool:\n    \"\"\"Return True if candidate is a prime integer using sqrt bound.\"\"\"\n    if candidate < 2:\n        return False\n    # Only test divisors up to square root\n    upper_bound = int(candidate ** 0.5) + 1\n    for divisor in range(2, upper_bound):\n        if candidate % divisor == 0:\n            return False\n    return True\n\nif __name__ == '__main__':\n    print('Prime' if is_prime(int(input())) else 'Not Prime')",
     ["Keep practising edge cases and efficient solutions"],
     [{"area": "Keep practising edge cases and efficient solutions", "suggestion": "Optimal trial division with clean structure."}],
     {"test_pass_rate": 1.0, "runtime_score": 0.93, "loop_count": 1, "function_count": 1, "conditional_count": 3,
      "complexity_score": 0.80, "naming_score": 0.94, "docstring_score": 1.0, "comment_score": 1.0, "syntax_valid": 1.0},
     "2026-10-17T19:05:00+05:30"),
    ("Sana_Demo", "fibonacci", "N-th Fibonacci Number", 95, "Advanced", 0.93, 3, 3,
     "def fib_iterative(count: int) -> int:\n    \"\"\"Iterative Fibonacci generator.\"\"\"\n    first, second = 0, 1\n    for _ in range(count):\n        first, second = second, first + second\n    return first\n\nprint(fib_iterative(int(input())))",
     ["Keep practising edge cases and efficient solutions"],
     [{"area": "Keep practising edge cases and efficient solutions", "suggestion": "Concise, readable, and efficient."}],
     {"test_pass_rate": 1.0, "runtime_score": 0.95, "loop_count": 1, "function_count": 1, "conditional_count": 0,
      "complexity_score": 0.95, "naming_score": 0.92, "docstring_score": 1.0, "comment_score": 0.0, "syntax_valid": 1.0},
     "2026-10-18T11:40:00+05:30"),
]


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_connection() as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            created_at TEXT NOT NULL
        )
        """)
        conn.execute("""
        CREATE TABLE IF NOT EXISTS problems (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            difficulty TEXT NOT NULL DEFAULT 'Intermediate',
            topic TEXT NOT NULL,
            description TEXT NOT NULL,
            input_hint TEXT NOT NULL,
            starter TEXT NOT NULL,
            solution TEXT NOT NULL,
            solution_explanation TEXT NOT NULL,
            tests_json TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        """)
        conn.execute("""
        CREATE TABLE IF NOT EXISTS submissions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_name TEXT NOT NULL,
            problem_id TEXT NOT NULL,
            problem_title TEXT NOT NULL,
            code TEXT NOT NULL DEFAULT '',
            score INTEGER NOT NULL,
            skill_level TEXT NOT NULL,
            confidence REAL NOT NULL,
            passed INTEGER NOT NULL,
            total_tests INTEGER NOT NULL,
            weak_areas TEXT NOT NULL,
            weak_line_highlights TEXT NOT NULL DEFAULT '[]',
            recommendations TEXT NOT NULL,
            features TEXT NOT NULL,
            integrity_summary TEXT NOT NULL DEFAULT 'Clean',
            hints_used INTEGER NOT NULL DEFAULT 0,
            is_seed INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL
        )
        """)
        existing_cols = {row["name"] for row in conn.execute("PRAGMA table_info(submissions)").fetchall()}
        if "code" not in existing_cols:
            conn.execute("ALTER TABLE submissions ADD COLUMN code TEXT NOT NULL DEFAULT ''")
        if "weak_line_highlights" not in existing_cols:
            conn.execute("ALTER TABLE submissions ADD COLUMN weak_line_highlights TEXT NOT NULL DEFAULT '[]'")
        if "is_seed" not in existing_cols:
            conn.execute("ALTER TABLE submissions ADD COLUMN is_seed INTEGER NOT NULL DEFAULT 0")
        if "integrity_summary" not in existing_cols:
            conn.execute("ALTER TABLE submissions ADD COLUMN integrity_summary TEXT NOT NULL DEFAULT 'Clean'")
        if "hints_used" not in existing_cols:
            conn.execute("ALTER TABLE submissions ADD COLUMN hints_used INTEGER NOT NULL DEFAULT 0")

        prob_cnt = conn.execute("SELECT COUNT(*) AS cnt FROM problems").fetchone()["cnt"]
        if prob_cnt == 0:
            now_iso = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
            for p in DEFAULT_PROBLEMS:
                conn.execute("""
                    INSERT INTO problems
                    (id, title, difficulty, topic, description, input_hint, starter, solution, solution_explanation, tests_json, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    p["id"], p["title"], p.get("difficulty", "Intermediate"), p["topic"],
                    p["description"], p["input_hint"], p["starter"], p["solution"],
                    p["solution_explanation"], json.dumps(p["tests"]), now_iso
                ))

        sub_cnt = conn.execute("SELECT COUNT(*) AS cnt FROM submissions").fetchone()["cnt"]
        if sub_cnt == 0:
            for item in SEED_SUBMISSIONS:
                (s_name, p_id, p_title, score, skill, conf, passed, total,
                 code, weak, recs, feats, created) = item
                conn.execute(
                    "INSERT OR IGNORE INTO students (name, created_at) VALUES (?, ?)",
                    (s_name, created)
                )
                conn.execute("""
                    INSERT INTO submissions
                    (student_name, problem_id, problem_title, code, score, skill_level, confidence,
                     passed, total_tests, weak_areas, weak_line_highlights, recommendations, features, is_seed, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?)
                """, (
                    s_name, p_id, p_title, code, score, skill, conf,
                    passed, total, json.dumps(weak), "[]", json.dumps(recs),
                    json.dumps(feats), created
                ))


def list_public_problems():
    init_db()
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT id, title, difficulty, topic, description, input_hint, starter
            FROM problems
            ORDER BY CASE difficulty
                WHEN 'Beginner' THEN 1
                WHEN 'Intermediate' THEN 2
                WHEN 'Advanced' THEN 3
                ELSE 4
            END, rowid ASC
        """).fetchall()
    return [dict(r) for r in rows]


def fetch_problem_by_id(problem_id):
    init_db()
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM problems WHERE id = ?", (problem_id,)).fetchone()
    if not row:
        return None
    item = dict(row)
    item["tests"] = json.loads(item["tests_json"])
    return item


def create_problem_record(problem_id, title, difficulty, topic, description, input_hint,
                          starter, solution, solution_explanation, tests):
    init_db()
    now_iso = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    with get_connection() as conn:
        exists = conn.execute("SELECT 1 FROM problems WHERE id = ?", (problem_id,)).fetchone()
        if exists:
            raise ValueError(f"Problem ID '{problem_id}' already exists.")
        conn.execute("""
            INSERT INTO problems
            (id, title, difficulty, topic, description, input_hint, starter, solution, solution_explanation, tests_json, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            problem_id, title, difficulty, topic, description, input_hint,
            starter, solution, solution_explanation, json.dumps(tests), now_iso
        ))
    return fetch_problem_by_id(problem_id)


def save_submission(student_name, problem_id, problem_title, code, score, skill_level,
                    confidence, passed, total_tests, weak_areas_list, highlights_list,
                    recommendations_list, features_dict, created_at=None,
                    integrity_summary="Clean", hints_used=0):
    clean_name = student_name.strip() or "Student"
    created = created_at or datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    with get_connection() as conn:
        conn.execute(
            "INSERT OR IGNORE INTO students (name, created_at) VALUES (?, ?)",
            (clean_name, created)
        )
        cursor = conn.execute("""
            INSERT INTO submissions
            (student_name, problem_id, problem_title, code, score, skill_level, confidence,
             passed, total_tests, weak_areas, weak_line_highlights, recommendations, features,
             integrity_summary, hints_used, is_seed, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, ?)
        """, (
            clean_name, problem_id, problem_title, code, score, skill_level, confidence,
            passed, total_tests, json.dumps(weak_areas_list), json.dumps(highlights_list),
            json.dumps(recommendations_list), json.dumps(features_dict),
            integrity_summary or "Clean", int(hints_used or 0), created
        ))
        return cursor.lastrowid


def fetch_training_records():
    """Load real labeled submissions directly from the SQLite database for ML training."""
    init_db()
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT features, skill_level, is_seed FROM submissions
            WHERE skill_level IN ('Beginner', 'Intermediate', 'Advanced')
        """).fetchall()
    records = []
    for row in rows:
        try:
            feats = json.loads(row["features"])
            feats["skill_level"] = row["skill_level"]
            feats["is_seed"] = row["is_seed"]
            records.append(feats)
        except (json.JSONDecodeError, TypeError):
            continue
    return records


def fetch_student_submissions(student_name, limit=100):
    clean_name = student_name.strip() or "Student"
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT * FROM submissions
            WHERE lower(student_name) = lower(?)
            ORDER BY id DESC LIMIT ?
        """, (clean_name, limit)).fetchall()
    return [dict(r) for r in reversed(rows)]


def fetch_database_stats():
    with get_connection() as conn:
        total = conn.execute("SELECT COUNT(*) AS c FROM submissions").fetchone()["c"]
        user_sub = conn.execute("SELECT COUNT(*) AS c FROM submissions WHERE is_seed = 0").fetchone()["c"]
        seed_sub = conn.execute("SELECT COUNT(*) AS c FROM submissions WHERE is_seed = 1").fetchone()["c"]
        students = conn.execute("SELECT COUNT(DISTINCT lower(student_name)) AS c FROM submissions").fetchone()["c"]
        prob_count = conn.execute("SELECT COUNT(*) AS c FROM problems").fetchone()["c"]
        dist_rows = conn.execute(
            "SELECT skill_level, COUNT(*) AS c FROM submissions GROUP BY skill_level"
        ).fetchall()
    return {
        "db_path": str(DB_PATH),
        "total_records": total,
        "user_submissions": user_sub,
        "benchmark_records": seed_sub,
        "distinct_students": students,
        "problem_count": prob_count,
        "class_distribution": {r["skill_level"]: r["c"] for r in dist_rows},
    }


def fetch_peer_submissions_for_problem(problem_id, exclude_student=None, limit=50):
    init_db()
    with get_connection() as conn:
        if exclude_student:
            rows = conn.execute("""
                SELECT student_name, code FROM submissions
                WHERE problem_id = ? AND lower(student_name) != lower(?) AND length(trim(code)) > 0
                ORDER BY id DESC LIMIT ?
            """, (problem_id, exclude_student.strip(), limit)).fetchall()
        else:
            rows = conn.execute("""
                SELECT student_name, code FROM submissions
                WHERE problem_id = ? AND length(trim(code)) > 0
                ORDER BY id DESC LIMIT ?
            """, (problem_id, limit)).fetchall()
    return [dict(r) for r in rows]


def recommend_next_problem(student_name, current_skill="Intermediate", weak_areas_list=None):
    """Recommend an unsolved problem matching the student's predicted skill level and weak topics."""
    init_db()
    clean_name = student_name.strip() or "Student"
    weak_areas_list = weak_areas_list or []
    with get_connection() as conn:
        solved_rows = conn.execute("""
            SELECT DISTINCT problem_id FROM submissions
            WHERE lower(student_name) = lower(?) AND passed = total_tests AND total_tests > 0
        """, (clean_name,)).fetchall()
        solved_ids = {r["problem_id"] for r in solved_rows}
        all_probs = conn.execute("""
            SELECT id, title, difficulty, topic, description
            FROM problems
            ORDER BY CASE difficulty
                WHEN 'Beginner' THEN 1
                WHEN 'Intermediate' THEN 2
                WHEN 'Advanced' THEN 3
                ELSE 4
            END, rowid ASC
        """).fetchall()

    unsolved = [dict(p) for p in all_probs if p["id"] not in solved_ids]
    if not unsolved:
        return None

    # Prefer unsolved problems at the student's predicted skill tier
    tier_matches = [p for p in unsolved if p["difficulty"].lower() == current_skill.lower()]
    candidates = tier_matches if tier_matches else unsolved

    # Boost problems related to Efficiency/Loops/Hashing if Efficiency was flagged
    if any("Efficiency" in w for w in weak_areas_list):
        eff_matches = [
            p for p in candidates
            if any(k in p["topic"].lower() for k in ("hash", "sliding", "binary", "efficiency", "dynamic"))
        ]
        if eff_matches:
            chosen = eff_matches[0]
            chosen["reason"] = f"Targets algorithm efficiency ({chosen['topic']}) at your {chosen['difficulty']} level."
            return chosen

    chosen = candidates[0]
    chosen["reason"] = f"Next unsolved {chosen['difficulty']} challenge in {chosen['topic']}."
    return chosen


def fetch_class_analytics():
    """Return student leaderboard and per-problem pass statistics from SQLite."""
    init_db()
    with get_connection() as conn:
        student_rows = conn.execute("""
            SELECT
                student_name,
                COUNT(*) AS attempts,
                ROUND(AVG(score), 1) AS avg_score,
                MAX(score) AS best_score,
                COUNT(DISTINCT CASE WHEN passed = total_tests AND total_tests > 0 THEN problem_id END) AS solved_count
            FROM submissions
            GROUP BY lower(student_name)
            ORDER BY avg_score DESC, solved_count DESC, attempts DESC
            LIMIT 25
        """).fetchall()

        prob_rows = conn.execute("""
            SELECT
                p.id,
                p.title,
                p.difficulty,
                p.topic,
                COUNT(s.id) AS attempts,
                ROUND(AVG(CASE WHEN s.total_tests > 0 THEN 100.0 * s.passed / s.total_tests ELSE 0 END), 1) AS avg_pass_pct,
                ROUND(AVG(s.score), 1) AS avg_score
            FROM problems p
            LEFT JOIN submissions s ON p.id = s.problem_id
            GROUP BY p.id
            ORDER BY attempts DESC, avg_score ASC
        """).fetchall()

    return {
        "leaderboard": [dict(r) for r in student_rows],
        "problem_stats": [dict(r) for r in prob_rows],
    }


def fetch_all_submissions_for_export():
    init_db()
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT id, student_name, problem_id, problem_title, score, skill_level,
                   confidence, passed, total_tests, weak_areas, features, is_seed, created_at
            FROM submissions
            ORDER BY id ASC
        """).fetchall()
    return [dict(r) for r in rows]


def fetch_submission_detail(submission_id):
    init_db()
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM submissions WHERE id = ?", (submission_id,)).fetchone()
    if not row:
        return None
    item = dict(row)
    prob = fetch_problem_by_id(item["problem_id"])
    item["weak_areas"] = json.loads(item.get("weak_areas") or "[]")
    item["recommendations"] = json.loads(item.get("recommendations") or "[]")
    item["features"] = json.loads(item.get("features") or "{}")
    item["reference_solution"] = prob["solution"] if prob else ""
    item["solution_explanation"] = prob["solution_explanation"] if prob else ""
    return item
