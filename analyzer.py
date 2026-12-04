import ast
import base64
import io
import os
import re
import subprocess
import sys
import time
from PIL import Image, ImageDraw, ImageFont
from ml import FEATURES

import difflib


def extract_ast_fingerprint(code):
    """Return a normalized sequence of AST node types (ignoring variable names and comments)."""
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return []
    ignored = (ast.Load, ast.Store, ast.Del, ast.Module, ast.Expr)
    tokens = []
    for node in ast.walk(tree):
        if isinstance(node, ignored):
            continue
        if isinstance(node, ast.Constant):
            tokens.append(f"Const:{type(node.value).__name__}")
        elif isinstance(node, (ast.Add, ast.Sub, ast.Mult, ast.Div, ast.FloorDiv, ast.Mod, ast.Eq, ast.NotEq, ast.Lt, ast.Gt)):
            tokens.append(f"Op:{type(node).__name__}")
        else:
            tokens.append(type(node).__name__)
    return tokens


def check_ast_similarity(code, peer_submissions):
    """Compare normalized AST structure against prior submissions for the same problem."""
    target_fp = extract_ast_fingerprint(code)
    if len(target_fp) < 6:
        return {"max_similarity": 0.0, "matched_student": None, "flagged": False}
    best_ratio = 0.0
    best_student = None
    for peer in peer_submissions:
        peer_code = peer.get("code", "")
        if not peer_code.strip():
            continue
        peer_fp = extract_ast_fingerprint(peer_code)
        if len(peer_fp) < 6:
            continue
        ratio = difflib.SequenceMatcher(None, target_fp, peer_fp).ratio()
        if ratio > best_ratio:
            best_ratio = ratio
            best_student = peer.get("student_name", "Another student")
    pct = round(best_ratio * 100, 1)
    return {
        "max_similarity": pct,
        "matched_student": best_student,
        "flagged": pct >= 85.0,
    }


BLOCKED_MODULES = {
    "os", "sys", "subprocess", "shutil", "pathlib", "socket", "urllib",
    "requests", "http", "ftplib", "ctypes", "multiprocessing", "threading",
    "importlib", "pty", "signal", "webbrowser", "pickle", "marshal",
}
BLOCKED_CALLS = {"eval", "exec", "compile", "__import__", "open", "breakpoint"}



def compute_mccabe_complexity(tree):
    """Compute exact McCabe Cyclomatic Complexity M = 1 + decision points."""
    decision_nodes = (
        ast.If, ast.IfExp, ast.For, ast.AsyncFor, ast.While,
        ast.ExceptHandler, ast.With, ast.AsyncWith, ast.Assert, ast.Match
    )
    score = 1
    for node in ast.walk(tree):
        if isinstance(node, decision_nodes):
            score += 1
        elif isinstance(node, ast.BoolOp):
            score += max(0, len(node.values) - 1)
        elif isinstance(node, ast.comprehension):
            score += 1 + len(node.ifs)
    return score


def maintainability_grade(cyclomatic, naming_score, docstring_score, line_count):
    """Return letter grade (A-F) based on cyclomatic complexity, naming, docstrings, and length."""
    points = 100
    if cyclomatic > 12:
        points -= 35
    elif cyclomatic > 8:
        points -= 22
    elif cyclomatic > 5:
        points -= 10
    if naming_score < 0.6:
        points -= 15
    if docstring_score == 0:
        points -= 10
    if line_count > 60:
        points -= 10
    if points >= 90:
        return "A"
    if points >= 80:
        return "B"
    if points >= 70:
        return "C"
    if points >= 60:
        return "D"
    return "F"


def generate_progressive_hints(problem):
    """Generate 3 progressive pedagogical hints from problem metadata & reference solution."""
    topic = problem.get("topic", "General")
    desc = problem.get("description", "")
    sol = problem.get("solution", "")
    exp = problem.get("solution_explanation", "")

    ds_clues = []
    if "dict" in sol or "{}" in sol or "seen" in sol or "counts" in sol:
        ds_clues.append("a Python dictionary (hash map) for O(1) lookups")
    if "stack" in sol or ".pop()" in sol:
        ds_clues.append("a list used as a LIFO stack")
    if "left" in sol and "right" in sol:
        ds_clues.append("two pointers (left and right)")
    if "dp" in sol:
        ds_clues.append("a 1D dynamic programming table")
    if "sorted(" in sol or ".sort(" in sol:
        ds_clues.append("sorting the input first")
    if not ds_clues:
        ds_clues.append("a clean single-pass loop with descriptive variables")

    hint_1 = f"Hint 1 (Approach & Data Structure): This is a {topic} problem. Consider using {', '.join(ds_clues)}."
    hint_2 = f"Hint 2 (Edge Cases & I/O): Re-read the input format carefully ({problem.get('input_hint', '').strip() or desc[:90]}). Check boundary cases such as empty/zero values, duplicates, or negative numbers, and match exact output capitalization."

    # Build a high-level structural outline from the reference solution without pasting full code
    outline_steps = []
    for raw_line in sol.splitlines():
        s = raw_line.strip()
        if s.startswith("def "):
            outline_steps.append(f"Define helper function `{s.split('(')[0].replace('def ', '')}(...)`")
        elif s.startswith("for ") or s.startswith("while "):
            outline_steps.append(f"Iterate using `{s.rstrip(':')}`")
        elif s.startswith("if ") or s.startswith("elif "):
            outline_steps.append(f"Check condition `{s.rstrip(':')}`")
    if not outline_steps:
        outline_steps = ["Read inputs from stdin", "Compute the result cleanly", "Print the final answer"]
    hint_3 = f"Hint 3 (Step-by-Step Outline & Complexity): {' -> '.join(outline_steps[:4])}. Target complexity: {exp}"
    return [hint_1, hint_2, hint_3]


def _loop_depth(node, depth=0):
    """Return maximum syntactic loop nesting depth below this node."""
    best = depth
    for child in ast.iter_child_nodes(node):
        next_depth = depth + 1 if isinstance(child, (ast.For, ast.While, ast.AsyncFor)) else depth
        best = max(best, _loop_depth(child, next_depth))
    return best


def _load_mono_font(size):
    candidates = [
        "consola.ttf",
        "cour.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
    ]
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            continue
    return ImageFont.load_default()


def _load_bold_font(size):
    candidates = [
        "consolab.ttf",
        "segoeuib.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ]
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            continue
    return ImageFont.load_default()


def check_ast_security(code):
    """Scan Python AST for blocked system/file modules or dangerous builtins before execution."""
    violations = []
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return violations

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                root_pkg = alias.name.split(".")[0]
                if root_pkg in BLOCKED_MODULES:
                    violations.append({
                        "line": getattr(node, "lineno", 1),
                        "detail": f"Blocked import '{alias.name}' is not allowed in the assessment sandbox.",
                    })
        elif isinstance(node, ast.ImportFrom) and node.module:
            root_pkg = node.module.split(".")[0]
            if root_pkg in BLOCKED_MODULES:
                violations.append({
                    "line": getattr(node, "lineno", 1),
                    "detail": f"Blocked module import from '{node.module}' is restricted for safety.",
                })
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.func.id in BLOCKED_CALLS:
                violations.append({
                    "line": getattr(node, "lineno", 1),
                    "detail": f"Built-in '{node.func.id}()' is blocked by the AST Security Filter.",
                })
    return violations


def render_code_line_photo(code, target_line, area, issue_message, fix_tip=""):
    """Render a crisp PNG snapshot highlighting the exact weak line with surrounding context."""
    lines = code.splitlines() or [""]
    total_lines = len(lines)
    target_line = max(1, min(target_line, total_lines))

    start_line = max(1, target_line - 2)
    end_line = min(total_lines, target_line + 2)
    snippet_lines = list(range(start_line, end_line + 1))

    font_code = _load_mono_font(15)
    font_header = _load_bold_font(14)
    font_note = _load_mono_font(13)

    max_text_len = max([len(lines[ln - 1]) for ln in snippet_lines] + [len(issue_message), 48])
    width = max(680, min(1040, 120 + max_text_len * 9))
    header_h = 46
    line_h = 30
    footer_h = 68 if fix_tip else 46
    height = header_h + len(snippet_lines) * line_h + footer_h + 16

    img = Image.new("RGB", (width, height), color=(21, 26, 42))
    draw = ImageDraw.Draw(img)

    draw.rectangle([0, 0, width, header_h], fill=(32, 39, 62))
    draw.rectangle([0, 0, 6, height], fill=(239, 68, 68))
    header_title = f"WEAK AREA: {area.upper()}  |  LINE {target_line}"
    draw.text((18, 14), header_title, fill=(252, 165, 165), font=font_header)

    y = header_h + 8
    for ln in snippet_lines:
        raw_text = lines[ln - 1].replace("\t", "    ")
        if len(raw_text) > 96:
            raw_text = raw_text[:93] + "..."
        is_target = (ln == target_line)
        if is_target:
            draw.rectangle([6, y - 3, width - 8, y + line_h - 5], fill=(82, 28, 38))
            draw.rectangle([6, y - 3, 12, y + line_h - 5], fill=(248, 113, 113))
            gutter_color = (254, 202, 202)
            text_color = (255, 255, 255)
            marker = "▶"
        else:
            gutter_color = (120, 132, 160)
            text_color = (203, 213, 225)
            marker = " "

        draw.text((16, y + 3), f"{marker} {ln:>3} |", fill=gutter_color, font=font_code)
        draw.text((92, y + 3), raw_text, fill=text_color, font=font_code)
        y += line_h

    footer_y = y + 6
    draw.rectangle([12, footer_y, width - 12, height - 10], fill=(38, 30, 48), outline=(185, 68, 82), width=1)
    msg_short = issue_message if len(issue_message) <= 95 else issue_message[:92] + "..."
    draw.text((22, footer_y + 8), f"Issue: {msg_short}", fill=(254, 202, 202), font=font_note)
    if fix_tip:
        tip_short = fix_tip if len(fix_tip) <= 95 else fix_tip[:92] + "..."
        draw.text((22, footer_y + 30), f"Fix:   {tip_short}", fill=(167, 243, 208), font=font_note)

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    encoded = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/png;base64,{encoded}"


def render_assessment_report_png(report_data):
    """Render a downloadable PNG evaluation report card combining score, metrics, and weak-line photos."""
    width = 960
    font_title = _load_bold_font(22)
    font_sub = _load_bold_font(15)
    font_body = _load_mono_font(14)

    line_imgs = []
    for h in report_data.get("weak_line_highlights", []):
        data_url = h.get("photo_data_url", "")
        if data_url.startswith("data:image/png;base64,"):
            raw = base64.b64decode(data_url.split(",", 1)[1])
            im = Image.open(io.BytesIO(raw)).convert("RGB")
            if im.width > width - 80:
                ratio = (width - 80) / im.width
                im = im.resize((int(im.width * ratio), int(im.height * ratio)))
            line_imgs.append(im)

    weak_list = report_data.get("weak_areas", [])
    recs_list = report_data.get("recommendations", [])

    total_height = (
        230
        + max(1, len(weak_list)) * 26
        + max(1, len(recs_list)) * 28
        + sum(im.height + 18 for im in line_imgs)
        + 90
    )

    canvas = Image.new("RGB", (width, total_height), color=(248, 250, 252))
    draw = ImageDraw.Draw(canvas)

    draw.rectangle([0, 0, width, 96], fill=(107, 92, 231))
    draw.text((32, 22), "CODESKILL AI — PRACTICAL ASSESSMENT REPORT", fill=(255, 255, 255), font=font_title)
    meta_line = (
        f"Student: {report_data.get('student_name', 'Student')}   |   "
        f"Problem: {report_data.get('problem', '')}   |   "
        f"Date: {report_data.get('created_at', '')}"
    )
    draw.text((32, 60), meta_line[:105], fill=(237, 233, 254), font=font_body)

    y = 116
    kpis = [
        ("SCORE", f"{report_data.get('score', 0)} / 100"),
        ("SKILL LEVEL", f"{report_data.get('skill_level', '—')} ({report_data.get('confidence', 0)}%)"),
        ("TESTS PASSED", f"{report_data.get('passed', 0)} / {report_data.get('total_tests', 0)}"),
        ("RUNTIME", f"{report_data.get('runtime_ms', 0)} ms"),
    ]
    card_w = (width - 64 - 36) // 4
    for idx, (label, val) in enumerate(kpis):
        x0 = 32 + idx * (card_w + 12)
        draw.rectangle([x0, y, x0 + card_w, y + 74], fill=(255, 255, 255), outline=(226, 232, 240), width=2)
        draw.text((x0 + 14, y + 12), label, fill=(100, 116, 139), font=font_body)
        draw.text((x0 + 14, y + 38), str(val), fill=(23, 32, 51), font=font_sub)

    y += 96
    draw.text((32, y), "IDENTIFIED WEAK AREAS & RECOMMENDATIONS", fill=(23, 32, 51), font=font_sub)
    y += 28
    for rec in recs_list:
        line_txt = f"• [{rec.get('area', '')}] {rec.get('suggestion', '')}"
        draw.text((40, y), line_txt[:102], fill=(51, 65, 85), font=font_body)
        y += 26

    y += 14
    draw.text((32, y), "ANNOTATED WEAK-AREA CODE LINE SNAPSHOTS", fill=(23, 32, 51), font=font_sub)
    y += 28
    if not line_imgs:
        draw.text((40, y), "No weak lines flagged — clean implementation!", fill=(23, 156, 118), font=font_body)
        y += 30
    else:
        for im in line_imgs:
            canvas.paste(im, (40, y))
            y += im.height + 18

    draw.text((32, total_height - 34), "Generated by CodeSkill AI · SQLite-backed Assessment System", fill=(148, 163, 184), font=font_body)

    buf = io.BytesIO()
    canvas.save(buf, format="PNG")
    return buf.getvalue()


def detect_weak_line_highlights(code, static, tests_result, security_violations=None):
    """Identify exact line numbers for weak areas and attach annotated code line photos."""
    highlights = []
    seen = set()
    lines = code.splitlines() or [""]

    def add_highlight(line_no, area, issue, fix_tip):
        ln = max(1, min(int(line_no or 1), len(lines)))
        key = (ln, area)
        if key in seen:
            return
        seen.add(key)
        code_line = lines[ln - 1].strip() or "(empty line)"
        photo_url = render_code_line_photo(code, ln, area, issue, fix_tip)
        highlights.append({
            "line": ln,
            "area": area,
            "code_snippet": code_line,
            "issue": issue,
            "fix_tip": fix_tip,
            "photo_data_url": photo_url,
        })

    if security_violations:
        for v in security_violations:
            add_highlight(
                v["line"],
                "AST Security Guard",
                v["detail"],
                "Remove restricted system/file imports and use standard stdin/stdout.",
            )
        return highlights

    if static.get("syntax_error"):
        match = re.search(r"line\s+(\d+)", static["syntax_error"])
        ln = int(match.group(1)) if match else 1
        add_highlight(
            ln,
            "Syntax & Correctness",
            static["syntax_error"],
            "Fix the Python syntax on this line before running tests.",
        )
        return highlights

    try:
        tree = ast.parse(code)
    except SyntaxError:
        return highlights

    for err in tests_result.get("errors", []):
        m = re.search(r'File "<string>", line (\d+)', err)
        if m:
            add_highlight(
                int(m.group(1)),
                "Correctness",
                f"Runtime error occurred here ({err.split(':', 1)[-1].strip()}).",
                "Check input types, indexing bounds, and edge cases on this line.",
            )

    if tests_result.get("pass_rate", 1.0) < 1.0 and not any(h["area"] == "Correctness" for h in highlights):
        output_lines = [
            getattr(n, "lineno", 1)
            for n in ast.walk(tree)
            if (isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "print")
            or isinstance(n, ast.Return)
        ]
        target_ln = output_lines[-1] if output_lines else len(lines)
        first_fail = next((t for t in tests_result.get("test_details", []) if not t.get("passed")), None)
        detail = (
            f"Expected {first_fail['expected']!r} but got {first_fail['actual']!r}."
            if first_fail else "Output did not match expected test output."
        )
        add_highlight(
            target_ln,
            "Correctness",
            f"Incorrect output produced here. {detail}",
            "Verify formula, boundary values (0, 1, negatives), and formatting.",
        )

    for node in ast.walk(tree):
        if isinstance(node, (ast.For, ast.While, ast.AsyncFor)):
            if _loop_depth(node) >= 2:
                add_highlight(
                    getattr(node, "lineno", 1),
                    "Efficiency",
                    "Nested loop detected here, causing quadratic O(n^2) or slower scaling.",
                    "Replace inner loop with a set/dict lookup or single-pass accumulator.",
                )
                break

    for fn in [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]:
        if any(isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == fn.name for n in ast.walk(fn)):
            add_highlight(
                getattr(fn, "lineno", 1),
                "Efficiency",
                f"Recursive calls inside '{fn.name}' can cause repeated work or stack overhead.",
                "Consider an iterative loop or memoization (@lru_cache).",
            )
            break

    if static.get("function_count", 0) == 0:
        first_stmt = tree.body[0] if tree.body else None
        ln = getattr(first_stmt, "lineno", 1)
        add_highlight(
            ln,
            "Functions and code reuse",
            "Logic runs at module top-level without a reusable function.",
            "Encapsulate your core algorithm inside a `def solve(...):` function.",
        )

    if static.get("naming_score", 1.0) < 0.6:
        bad_names = [
            n for n in ast.walk(tree)
            if isinstance(n, ast.Name)
            and isinstance(n.ctx, ast.Store)
            and not (n.id.islower() and len(n.id) > 1 or "_" in n.id)
            and n.id not in {"i", "j", "n", "_"}
        ]
        if not bad_names:
            bad_names = [
                n for n in ast.walk(tree)
                if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store) and len(n.id) == 1 and n.id != "_"
            ]
        if bad_names:
            target = bad_names[0]
            add_highlight(
                getattr(target, "lineno", 1),
                "Readable variable names",
                f"Identifier '{target.id}' is short or not descriptive snake_case.",
                f"Rename '{target.id}' to a clear descriptive name (e.g., total_sum, count).",
            )

    if static.get("docstring_score", 1.0) == 0:
        funcs = [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
        target_ln = getattr(funcs[0], "lineno", 1) if funcs else 1
        add_highlight(
            target_ln,
            "Documentation",
            "Missing docstring explaining the purpose, inputs, and output.",
            'Add a concise triple-quoted """docstring""" right below this line.',
        )

    return highlights


def inspect_code(code):
    result = {
        "loop_count": 0, "function_count": 0, "conditional_count": 0,
        "complexity_score": 0.0, "naming_score": 0.0,
        "docstring_score": 0.0, "comment_score": 0.0, "syntax_valid": 0.0,
        "syntax_error": None, "max_loop_depth": 0,
        "cyclomatic_complexity": 1, "maintainability_grade": "A",
        "time_complexity_estimate": "Unknown", "space_complexity_estimate": "Unknown",
        "complexity_notes": [], "ast_summary": [],
    }
    try:
        tree = ast.parse(code)
        result["syntax_valid"] = 1.0
    except SyntaxError as exc:
        result["syntax_error"] = f"Syntax error on line {exc.lineno}: {exc.msg}"
        result["complexity_notes"] = ["Fix the syntax error before structural analysis can be completed."]
        return result

    nodes = list(ast.walk(tree))
    loops = [n for n in nodes if isinstance(n, (ast.For, ast.While, ast.AsyncFor))]
    funcs = [n for n in nodes if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    conditionals = [n for n in nodes if isinstance(n, (ast.If, ast.IfExp, ast.Match))]
    result["loop_count"] = len(loops)
    result["function_count"] = len(funcs)
    result["conditional_count"] = len(conditionals)
    result["max_loop_depth"] = _loop_depth(tree)

    names = [n.id for n in nodes if isinstance(n, ast.Name)]
    if names:
        good = sum((name.islower() or "_" in name) and not name.startswith("__") for name in names)
        result["naming_score"] = good / len(names)
    else:
        result["naming_score"] = 0.8
    result["docstring_score"] = float(any(ast.get_docstring(n) for n in [tree, *funcs]))
    result["comment_score"] = float("#" in code)

    recursive_funcs = set()
    for fn in funcs:
        if any(isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == fn.name
               for n in ast.walk(fn)):
            recursive_funcs.add(fn.name)
    if result["max_loop_depth"] >= 2:
        result["time_complexity_estimate"] = "Potentially O(n²) or higher"
        result["complexity_notes"].append("Nested loops were detected; check whether each loop scales with input size.")
    elif result["loop_count"] == 1:
        result["time_complexity_estimate"] = "Potentially O(n)"
        result["complexity_notes"].append("A loop was detected; if it traverses the input once, time may grow linearly.")
    elif result["loop_count"] > 1:
        result["time_complexity_estimate"] = "Potentially O(n) to O(n²), depending on loop structure"
        result["complexity_notes"].append("Multiple loops were detected; their nesting and input ranges determine total growth.")
    else:
        result["time_complexity_estimate"] = "Potentially O(1), excluding recursive/library work"
        result["complexity_notes"].append("No explicit loops were detected; recursion and library calls can still take significant time.")
    if recursive_funcs:
        result["time_complexity_estimate"] += "; recursion needs manual review"
        result["complexity_notes"].append("Self-recursive function(s) detected: " + ", ".join(sorted(recursive_funcs)) + ".")

    growing_containers = any(isinstance(n, (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)) for n in nodes)
    list_building = any(isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in {"list", "set", "dict"} for n in nodes)
    append_calls = any(isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in {"append", "extend", "add", "update"} for n in nodes)
    if growing_containers or list_building or append_calls:
        result["space_complexity_estimate"] = "Potentially O(n) auxiliary space"
        result["complexity_notes"].append("A collection may grow with input size; verify how many elements it stores.")
    elif recursive_funcs:
        result["space_complexity_estimate"] = "Potentially O(d) call-stack space; review recursion depth"
    else:
        result["space_complexity_estimate"] = "Potentially O(1) auxiliary space, excluding input/output"
        result["complexity_notes"].append("No obvious growing collection was detected.")

    result["ast_summary"] = [
        f"{result['loop_count']} loop(s)", f"{result['function_count']} function(s)",
        f"{result['conditional_count']} conditional(s)", f"maximum loop nesting: {result['max_loop_depth']}"
    ]
    cyc = compute_mccabe_complexity(tree)
    result["cyclomatic_complexity"] = cyc
    result["maintainability_grade"] = maintainability_grade(
        cyc, result["naming_score"], result["docstring_score"], len(code.splitlines())
    )
    branches = result["loop_count"] + result["conditional_count"]
    result["complexity_score"] = max(0.0, min(1.0, 1.0 - branches / 20.0))
    return result


def run_custom_stdin(code, custom_input="", timeout=2.0):
    """Execute user code on custom stdin input after AST security check (without saving to DB)."""
    if not code.strip():
        return {"ok": False, "stdout": "", "stderr": "Code is empty.", "runtime_ms": 0}
    try:
        ast.parse(code)
    except SyntaxError as exc:
        return {"ok": False, "stdout": "", "stderr": f"Syntax error on line {exc.lineno}: {exc.msg}", "runtime_ms": 0}

    violations = check_ast_security(code)
    if violations:
        msg = " | ".join(f"Line {v['line']}: {v['detail']}" for v in violations)
        return {"ok": False, "stdout": "", "stderr": f"Security Guard Blocked Execution: {msg}", "runtime_ms": 0}

    started = time.perf_counter()
    try:
        proc = subprocess.run(
            [sys.executable, "-I", "-c", code],
            input=custom_input,
            text=True,
            capture_output=True,
            timeout=timeout,
            cwd=os.getcwd(),
            env={"PATH": os.environ.get("PATH", "")},
        )
        elapsed = round((time.perf_counter() - started) * 1000, 2)
        return {
            "ok": proc.returncode == 0,
            "stdout": proc.stdout,
            "stderr": proc.stderr,
            "runtime_ms": elapsed,
        }
    except subprocess.TimeoutExpired:
        return {"ok": False, "stdout": "", "stderr": "Execution timed out (2.0s limit).", "runtime_ms": round(timeout * 1000, 2)}
    except Exception as exc:
        return {"ok": False, "stdout": "", "stderr": str(exc), "runtime_ms": 0}


def run_tests(code, tests, timeout=2.0):
    passed = 0
    total_runtime = 0.0
    errors = []
    test_details = []
    if not code.strip():
        return {"passed": 0, "total": len(tests), "pass_rate": 0.0, "runtime_ms": 0, "test_details": [], "errors": ["Code is empty."]}
    for index, test in enumerate(tests, start=1):
        started = time.perf_counter()
        try:
            proc = subprocess.run(
                [sys.executable, "-I", "-c", code], input=test["input"], text=True,
                capture_output=True, timeout=timeout, cwd=os.getcwd(),
                env={"PATH": os.environ.get("PATH", "")}
            )
            elapsed = (time.perf_counter() - started) * 1000
            total_runtime += elapsed
            output = proc.stdout.strip()
            expected = str(test["expected"]).strip()
            ok = proc.returncode == 0 and output == expected
            if ok:
                passed += 1
            else:
                message = (proc.stderr.strip().splitlines()[-1] if proc.stderr.strip() else f"Expected {expected!r}, got {output!r}")
                errors.append(f"Test {index}: {message[:180]}")
            details = {"test": index, "passed": ok, "expected": expected, "actual": output[:180], "runtime_ms": round(elapsed, 2)}
        except subprocess.TimeoutExpired:
            total_runtime += timeout * 1000
            errors.append(f"Test {index}: time limit exceeded.")
            details = {"test": index, "passed": False, "expected": str(test["expected"]), "actual": "Timed out", "runtime_ms": round(timeout * 1000, 2)}
        except Exception as exc:
            errors.append(f"Test {index}: {str(exc)[:180]}")
            details = {"test": index, "passed": False, "expected": str(test["expected"]), "actual": "Execution error", "runtime_ms": 0}
        test_details.append(details)
    return {"passed": passed, "total": len(tests), "pass_rate": passed / len(tests) if tests else 0.0,
            "runtime_ms": round(total_runtime, 2), "test_details": test_details, "errors": errors}


def qualitative_feedback(static, tests_result, security_violations=None):
    feedback = []
    if security_violations:
        for v in security_violations:
            feedback.append({"type": "error", "title": "AST Security Guard", "message": f"Line {v['line']}: {v['detail']}"})
        return feedback
    if static["syntax_error"]:
        feedback.append({"type": "error", "title": "Syntax", "message": static["syntax_error"]})
        return feedback
    if tests_result["pass_rate"] == 1:
        feedback.append({"type": "success", "title": "Correctness", "message": "All provided test cases passed."})
    else:
        feedback.append({"type": "warning", "title": "Correctness", "message": f"{tests_result['passed']} of {tests_result['total']} test cases passed."})
    feedback.append({"type": "info", "title": "AST structure", "message": ", ".join(static["ast_summary"]) + "."})
    feedback.append({"type": "info", "title": "Estimated time complexity", "message": static["time_complexity_estimate"] + "."})
    feedback.append({"type": "info", "title": "Estimated space complexity", "message": static["space_complexity_estimate"] + "."})
    if static["max_loop_depth"] >= 2:
        feedback.append({"type": "warning", "title": "Efficiency review", "message": "Nested loops detected; consider a hash map/set or single-pass approach."})
    if static["docstring_score"] == 0:
        feedback.append({"type": "tip", "title": "Readability", "message": "Add a short docstring explaining the function or module."})
    return feedback


def analyze(code, tests):
    static = inspect_code(code)
    security_violations = check_ast_security(code) if not static["syntax_error"] else []
    if security_violations:
        sec_errors = [f"Line {v['line']}: {v['detail']}" for v in security_violations]
        tests_result = {"passed": 0, "total": len(tests), "pass_rate": 0.0, "runtime_ms": 0, "test_details": [], "errors": sec_errors}
    elif static["syntax_error"]:
        tests_result = {"passed": 0, "total": len(tests), "pass_rate": 0.0, "runtime_ms": 0, "test_details": [], "errors": [static["syntax_error"]]}
    else:
        tests_result = run_tests(code, tests)

    runtime = tests_result["runtime_ms"]
    runtime_score = max(0.0, min(1.0, 1.0 - runtime / max(1, len(tests) * 1000)))
    features = {
        "test_pass_rate": tests_result["pass_rate"], "runtime_score": runtime_score,
        "loop_count": min(static["loop_count"], 12), "function_count": min(static["function_count"], 12),
        "conditional_count": min(static["conditional_count"], 12), "complexity_score": static["complexity_score"],
        "naming_score": static["naming_score"], "docstring_score": static["docstring_score"],
        "comment_score": static["comment_score"], "syntax_valid": static["syntax_valid"],
    }
    overall = 0 if security_violations else round(100 * (0.70 * tests_result["pass_rate"] + 0.15 * runtime_score + 0.15 * static["complexity_score"]))
    line_highlights = detect_weak_line_highlights(code, static, tests_result, security_violations)
    return {
        "score": overall,
        "static": static,
        "tests": tests_result,
        "features": features,
        "security_violations": security_violations,
        "qualitative_feedback": qualitative_feedback(static, tests_result, security_violations),
        "weak_line_highlights": line_highlights,
    }


def weak_areas(result):
    if result.get("security_violations"):
        return ["Security Policy Violation (Restricted Import/Builtin)"]
    features = result["features"]
    weak = []
    if features["test_pass_rate"] < 1:
        weak.append("Correctness")
    if features["runtime_score"] < 0.55 or result["static"].get("max_loop_depth", 0) >= 2:
        weak.append("Efficiency")
    if features["function_count"] == 0:
        weak.append("Functions and code reuse")
    if features["naming_score"] < 0.6:
        weak.append("Readable variable names")
    if features["docstring_score"] == 0:
        weak.append("Documentation")
    if not weak:
        weak = ["Keep practising edge cases and efficient solutions"]
    return weak


def recommendations(weak, topic):
    suggestions = {
        "Security Policy Violation (Restricted Import/Builtin)": "Remove blocked system/file modules (os, sys, subprocess, open) and read/write via standard input/output.",
        "Correctness": "Test normal, boundary, and unusual inputs; compare expected and actual output.",
        "Efficiency": "Review repeated work and nested loops; compare alternative algorithms and consider their time and space complexity.",
        "Functions and code reuse": "Practise splitting a solution into small, reusable functions.",
        "Readable variable names": "Use descriptive names and consistent snake_case.",
        "Documentation": "Add a short docstring explaining the purpose of the program or function.",
        "Keep practising edge cases and efficient solutions": "Try a harder problem and explain its estimated time and space complexity.",
    }
    return [{"area": area, "suggestion": suggestions.get(area, f"Practise more {topic} problems.")} for area in weak]
