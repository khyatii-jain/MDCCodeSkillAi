let problems = [];
let progressChart = null;
let skillsChart = null;
let importanceChart = null;
let timerInterval = null;
let timerStartMs = null;

let currentHints = [];
let revealedHintCount = 0;
let tabSwitchCount = 0;
let largePasteCount = 0;

const $ = (id) => document.getElementById(id);

function escapeHtml(value) {
  return String(value ?? "").replace(/[&<>"']/g, ch => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  })[ch]);
}
function toast(message) {
  $("toast").textContent = message;
  $("toast").classList.remove("hidden");
  setTimeout(() => $("toast").classList.add("hidden"), 3500);
}
function currentName() {
  return $("studentName").value.trim() || "Student";
}
function updateName() {
  $("headerName").textContent = currentName();
}
function updateIntegrityBadge() {
  const badge = $("integrityBadge");
  if (!badge) return;
  if (tabSwitchCount === 0 && largePasteCount === 0) {
    badge.textContent = "🛡 Integrity: Clean";
    badge.style.background = "#e5f8f0";
    badge.style.color = "#179c76";
  } else {
    badge.textContent = `⚠ Integrity: ${tabSwitchCount} tab switch, ${largePasteCount} paste`;
    badge.style.background = "#fef2f2";
    badge.style.color = "#b91c1c";
  }
}
function resetAttemptTelemetry() {
  tabSwitchCount = 0;
  largePasteCount = 0;
  currentHints = [];
  revealedHintCount = 0;
  $("hintsBox").innerHTML = "";
  $("hintsBox").classList.add("hidden");
  $("nextHintBtn").textContent = "💡 Get Hint (1/3)";
  $("nextHintBtn").disabled = false;
  updateIntegrityBadge();
}
async function api(url, options = {}) {
  const response = await fetch(url, options);
  const body = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(body.detail || "Request failed");
  return body;
}
function formatSeconds(sec) {
  const m = String(Math.floor(sec / 60)).padStart(2, "0");
  const s = String(sec % 60).padStart(2, "0");
  return `${m}:${s}`;
}
function toggleTimer() {
  const btn = $("toggleTimerBtn");
  if (timerInterval) {
    clearInterval(timerInterval);
    timerInterval = null;
    timerStartMs = null;
    $("timerDisplay").textContent = "⏱ 00:00";
    btn.textContent = "Start Timed Challenge";
    toast("Timer stopped and reset.");
  } else {
    timerStartMs = Date.now();
    btn.textContent = "Stop Timer";
    timerInterval = setInterval(() => {
      const elapsed = Math.floor((Date.now() - timerStartMs) / 1000);
      $("timerDisplay").textContent = `⏱ ${formatSeconds(elapsed)}`;
    }, 1000);
    toast("Timed challenge started!");
  }
}
function getElapsedSeconds() {
  if (!timerStartMs) return null;
  return Math.max(1, Math.floor((Date.now() - timerStartMs) / 1000));
}
function filteredProblems() {
  const diff = $("difficultyFilter").value;
  if (diff === "All") return problems;
  const subset = problems.filter(p => p.difficulty === diff);
  return subset.length ? subset : problems;
}
function selectedProblem() {
  return problems.find(p => p.id === $("problemSelect").value);
}
function openRecommendedProblem(probId) {
  $("difficultyFilter").value = "All";
  populateProblemDropdown();
  $("problemSelect").value = probId;
  showProblem();
  loadStarter();
  document.getElementById("practice").scrollIntoView({ behavior: "smooth" });
  toast("Loaded recommended problem into editor!");
}
function populateProblemDropdown() {
  const list = filteredProblems();
  $("problemSelect").innerHTML = list.map(p =>
    `<option value="${escapeHtml(p.id)}">[${escapeHtml(p.difficulty)}] ${escapeHtml(p.title)}</option>`
  ).join("");
  showProblem();
  loadStarter();
}
function showProblem() {
  const p = selectedProblem();
  if (!p) return;
  resetAttemptTelemetry();
  $("problemMetaBadges").innerHTML = `
    <span class="diff-badge diff-${escapeHtml(p.difficulty)}">${escapeHtml(p.difficulty)}</span>
    <span class="pill">${escapeHtml(p.topic)}</span>
  `;
  $("problemDescription").textContent = p.description;
  $("inputHint").textContent = p.input_hint;
  $("problemSolutionBox").classList.add("hidden");
  $("toggleSolutionBtn").textContent = "View solution";
}
async function revealNextHint() {
  const p = selectedProblem();
  if (!p) return;
  try {
    if (!currentHints.length) {
      const data = await api(`/api/problems/${encodeURIComponent(p.id)}/hints`);
      currentHints = data.hints || [];
    }
    if (revealedHintCount < currentHints.length) {
      revealedHintCount += 1;
      const box = $("hintsBox");
      box.innerHTML = currentHints.slice(0, revealedHintCount)
        .map(h => `<div class="hint-item">${escapeHtml(h)}</div>`)
        .join("");
      box.classList.remove("hidden");
      if (revealedHintCount < currentHints.length) {
        $("nextHintBtn").textContent = `💡 Get Hint (${revealedHintCount + 1}/${currentHints.length})`;
      } else {
        $("nextHintBtn").textContent = "💡 All 3 Hints Shown";
        $("nextHintBtn").disabled = true;
      }
    }
  } catch (err) {
    toast(err.message);
  }
}
async function toggleProblemSolution() {
  const box = $("problemSolutionBox");
  const btn = $("toggleSolutionBtn");
  if (!box.classList.contains("hidden")) {
    box.classList.add("hidden");
    btn.textContent = "View solution";
    return;
  }
  const p = selectedProblem();
  if (!p) return;
  try {
    const data = await api(`/api/problems/${encodeURIComponent(p.id)}/solution`);
    box.innerHTML = `
      <b>Reference Solution (${escapeHtml(data.title)})</b>
      <pre class="solution-code"><code>${escapeHtml(data.solution)}</code></pre>
      <p class="muted">${escapeHtml(data.solution_explanation)}</p>
      <button type="button" class="btn btn-secondary" id="copyRefToEditor">Load solution into editor</button>
    `;
    box.classList.remove("hidden");
    btn.textContent = "Hide solution";
    $("copyRefToEditor").addEventListener("click", () => {
      $("codeEditor").value = data.solution;
      toast("Reference solution loaded into editor.");
    });
  } catch (err) {
    toast(err.message);
  }
}
async function loadProblems() {
  problems = await api("/api/problems");
  populateProblemDropdown();
}
function loadStarter() {
  const p = selectedProblem();
  if (p) $("codeEditor").value = p.starter;
}
async function runCustomInput() {
  const btn = $("runCustomBtn");
  const out = $("customOutput");
  btn.disabled = true;
  out.textContent = "Running your code on custom input...";
  try {
    const res = await api("/api/run-custom", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ code: $("codeEditor").value, custom_input: $("customStdin").value })
    });
    if (res.ok) {
      out.style.color = "#a7f3d0";
      out.textContent = `Your Output (${res.runtime_ms} ms):\n${res.stdout || "(no stdout output)"}`;
    } else {
      out.style.color = "#fca5a5";
      out.textContent = `Error:\n${res.stderr || "Execution failed"}`;
    }
  } catch (err) {
    out.style.color = "#fca5a5";
    out.textContent = err.message;
  } finally {
    btn.disabled = false;
  }
}
async function runReferenceOnCustomInput() {
  const p = selectedProblem();
  if (!p) return;
  const btn = $("runRefBtn");
  const out = $("customOutput");
  btn.disabled = true;
  out.textContent = "Computing expected output from reference solution...";
  try {
    const res = await api("/api/run-reference", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ problem_id: p.id, custom_input: $("customStdin").value })
    });
    if (res.ok) {
      out.style.color = "#93c5fd";
      out.textContent = `Expected Output (${res.problem_title}, ${res.runtime_ms} ms):\n${res.stdout || "(no stdout output)"}`;
    } else {
      out.style.color = "#fca5a5";
      out.textContent = `Reference Error:\n${res.stderr || "Execution failed"}`;
    }
  } catch (err) {
    out.style.color = "#fca5a5";
    out.textContent = err.message;
  } finally {
    btn.disabled = false;
  }
}
function renderResult(r) {
  const securityAlert = (r.security_violations || []).length
    ? `<div class="security-banner"><b>AST Security Guard Blocked Execution:</b> ${r.security_violations.map(v => `Line ${v.line}: ${escapeHtml(v.detail)}`).join(" | ")}</div>`
    : "";

  const integrity = r.integrity || { status: "Clean", clean: true };
  const integrityBanner = integrity.clean
    ? `<div class="similarity-ok"><b>Exam Integrity Telemetry:</b> ${escapeHtml(integrity.status)} · ${r.hints_used || 0}/3 hints used.</div>`
    : `<div class="similarity-warn"><b>Exam Integrity Alert:</b> ${escapeHtml(integrity.status)} · ${r.hints_used || 0}/3 hints used.</div>`;

  const sim = r.similarity || { max_similarity: 0, flagged: false };
  const simBanner = sim.matched_student
    ? (sim.flagged
        ? `<div class="similarity-warn"><b>AST Plagiarism Check:</b> ${sim.max_similarity}% structural AST similarity detected with peer submission by <b>${escapeHtml(sim.matched_student)}</b>.</div>`
        : `<div class="similarity-ok"><b>AST Originality Check Passed:</b> Max peer structural similarity is ${sim.max_similarity}%.</div>`)
    : "";

  const nextCard = r.next_problem
    ? `<div class="next-banner" style="margin-top:16px;margin-bottom:0">
        <div>
          <span class="pill">ADAPTIVE NEXT STEP</span>
          <b style="margin-left:8px">${escapeHtml(r.next_problem.title)} (${escapeHtml(r.next_problem.difficulty)})</b>
          <p class="muted" style="margin-top:4px">${escapeHtml(r.next_problem.reason)}</p>
        </div>
        <button type="button" class="btn btn-primary" id="tryNextBtn">Try Next Problem →</button>
      </div>`
    : "";

  const timeTag = r.time_taken_sec ? ` · Solved in ${formatSeconds(r.time_taken_sec)}` : "";
  const cyc = r.static.cyclomatic_complexity ?? 1;
  const grade = r.static.maintainability_grade ?? "A";

  const testRows = r.test_details.map(t => `
    <div class="test-row"><span>Test ${t.test}</span><span class="${t.passed ? "success" : "fail"}">${t.passed ? "Passed" : "Failed"} · ${escapeHtml(t.runtime_ms)} ms</span></div>
  `).join("");
  const weak = r.weak_areas.map(x => `<li>${escapeHtml(x)}</li>`).join("");
  const recs = r.recommendations.map(x => `<li><b>${escapeHtml(x.area)}:</b> ${escapeHtml(x.suggestion)}</li>`).join("");
  const errors = r.errors.length ? `<ul class="result-list">${r.errors.map(x => `<li class="fail">${escapeHtml(x)}</li>`).join("")}</ul>` : `<p class="success">No test errors reported.</p>`;
  const feedback = (r.qualitative_feedback || []).map(x => `<li><b>${escapeHtml(x.title)}:</b> ${escapeHtml(x.message)}</li>`).join("");
  const astSummary = (r.static.ast_summary || []).map(x => `<span class="tag">${escapeHtml(x)}</span>`).join(" ");

  const linePhotos = (r.weak_line_highlights || []).length
    ? `<section class="line-photos-section">
        <h3>Weak Areas — Highlighted Code Line Photos</h3>
        <p class="muted">Annotated snapshots highlighting the exact lines in your code that need attention.</p>
        <div class="line-photo-grid">
          ${r.weak_line_highlights.map(h => `
            <article class="line-photo-card">
              <div class="line-photo-meta">
                <span class="line-badge">Line ${h.line} · ${escapeHtml(h.area)}</span>
                <code>${escapeHtml(h.code_snippet)}</code>
              </div>
              <img class="line-photo-img" src="${h.photo_data_url}" alt="Code line ${h.line} highlight">
              <p class="muted"><b>Fix tip:</b> ${escapeHtml(h.fix_tip)}</p>
            </article>
          `).join("")}
        </div>
      </section>`
    : `<section class="line-photos-section"><p class="success">No weak code lines flagged — clean implementation!</p></section>`;

  const solutionBlock = r.solution
    ? `<section class="solution-section">
        <div class="editor-head" style="padding:0 0 8px 0;border:0">
          <h3>Reference Solution</h3>
          <button type="button" class="btn btn-secondary" id="applySolutionBtn">Use solution in editor</button>
        </div>
        <pre class="solution-code"><code>${escapeHtml(r.solution)}</code></pre>
        <p class="muted"><b>Why this works:</b> ${escapeHtml(r.solution_explanation || "")}</p>
      </section>`
    : "";

  $("resultArea").innerHTML = `
    <article class="result-card">
      <div class="result-top">
        <div>
          <p class="eyebrow">SUBMISSION #${r.id} · ${escapeHtml(r.difficulty || "")}${escapeHtml(timeTag)}</p>
          <h2>${escapeHtml(r.problem)}</h2>
          <p class="muted">Saved to SQLite database (<code>data/codeskill.db</code>).</p>
        </div>
        <div style="display:flex;align-items:center;gap:14px">
          <a class="btn btn-secondary" href="/api/submissions/${r.id}/report.png" download>⬇ Download Report Card (PNG)</a>
          <div class="score-circle">${r.score}<span style="font-size:12px;color:#9299aa"> / 100</span></div>
        </div>
      </div>
      ${securityAlert}
      ${integrityBanner}
      ${simBanner}
      <div class="stats" style="margin-top:20px">
        <article class="stat-card"><small>AI skill estimate</small><strong class="skill-text">${escapeHtml(r.skill_level)}</strong><small>${r.confidence}% model confidence</small></article>
        <article class="stat-card"><small>Test cases passed</small><strong>${r.passed}/${r.total_tests}</strong><small>Runtime: ${escapeHtml(r.runtime_ms)} ms</small></article>
        <article class="stat-card"><small>Cyclomatic complexity</small><strong>M = ${cyc}</strong><small>Maintainability: <span class="grade-badge">Grade ${escapeHtml(grade)}</span></small></article>
        <article class="stat-card"><small>AST peer similarity</small><strong>${sim.max_similarity}%</strong><small>${sim.flagged ? "High overlap flagged" : "Original structure"}</small></article>
      </div>
      ${nextCard}
      ${linePhotos}
      <div class="result-columns"><div><h3>Test results</h3>${testRows}<h3>Errors</h3>${errors}<h3>AST structure summary</h3><p>${astSummary}</p></div><div><h3>Weak areas</h3><ul class="result-list">${weak}</ul><h3>Personalized recommendations</h3><ul class="result-list">${recs}</ul></div></div>
      ${solutionBlock}
      <section class="analysis-feedback"><h3>Qualitative code feedback</h3><ul class="result-list">${feedback}</ul><p><b>Estimated time complexity:</b> ${escapeHtml(r.static.time_complexity_estimate || "Unknown")}</p><p><b>Estimated space complexity:</b> ${escapeHtml(r.static.space_complexity_estimate || "Unknown")}</p></section>
      <p class="footnote">${escapeHtml(r.ml_notice || "")}</p>
    </article>`;
  $("resultArea").classList.remove("hidden");
  if ($("applySolutionBtn")) {
    $("applySolutionBtn").addEventListener("click", () => {
      $("codeEditor").value = r.solution;
      toast("Reference solution loaded into editor.");
    });
  }
  if ($("tryNextBtn") && r.next_problem) {
    $("tryNextBtn").addEventListener("click", () => openRecommendedProblem(r.next_problem.id));
  }
  $("resultArea").scrollIntoView({ behavior: "smooth", block: "start" });
}
async function submitCode() {
  const button = $("submitCode");
  if (!$("codeEditor").value.trim()) return toast("Please write or load some Python code first.");
  button.disabled = true;
  button.textContent = "Analysing…";
  const elapsedSec = getElapsedSeconds();
  try {
    const result = await api("/api/submit", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        student_name: currentName(),
        problem_id: $("problemSelect").value,
        code: $("codeEditor").value,
        time_taken_sec: elapsedSec,
        tab_switches: tabSwitchCount,
        large_pastes: largePasteCount,
        hints_used: revealedHintCount
      })
    });
    renderResult(result);
    await refreshDashboard();
    await loadClassAnalytics();
    await loadModelInfo();
    toast("Submission graded and saved to SQLite.");
  } catch (err) {
    toast(err.message);
  } finally {
    button.disabled = false;
    button.textContent = "Analyse & Grade ↗";
  }
}
async function openDiffModal(submissionId) {
  try {
    const data = await api(`/api/submissions/${submissionId}`);
    $("diffModalTitle").textContent = `#${data.id} · ${data.problem_title} (${data.score}/100)`;
    $("diffModalMeta").textContent = `Skill: ${data.skill_level} · Tests: ${data.passed}/${data.total_tests} · Integrity: ${data.integrity_summary || "Clean"} · Hints used: ${data.hints_used || 0}`;
    $("diffStudentCode").textContent = data.code || "(Code not stored for legacy seed record)";
    $("diffRefCode").textContent = data.reference_solution || "(No reference solution)";
    $("diffModalExp").textContent = data.solution_explanation ? `Complexity & Approach: ${data.solution_explanation}` : "";
    $("diffModal").classList.remove("hidden");
  } catch (err) {
    toast(err.message);
  }
}
function drawCharts(history) {
  if (typeof Chart === "undefined") return;
  const labels = history.map((h, i) => `#${i + 1}`);
  if (progressChart) progressChart.destroy();
  progressChart = new Chart($("progressChart"), {
    type: "line",
    data: { labels, datasets: [{ label: "Score", data: history.map(h => h.score), borderColor: "#7567e8", backgroundColor: "rgba(117,103,232,.12)", fill: true, tension: .35, pointRadius: 4 }] },
    options: { responsive: true, maintainAspectRatio: false, scales: { y: { min: 0, max: 100, ticks: { stepSize: 20 }, grid: { color: "#edf0f5" } }, x: { grid: { display: false } } }, plugins: { legend: { display: false } } }
  });
  if (skillsChart) skillsChart.destroy();
  const latest = history.length ? history[history.length - 1] : null;
  const featureScores = latest ? [
    Math.round(latest.score), Math.round(latest.passed / Math.max(1, latest.total_tests) * 100),
    latest.weak_areas.includes("Efficiency") ? 35 : 75,
    latest.weak_areas.includes("Readable variable names") ? 35 : 75,
    latest.weak_areas.includes("Documentation") ? 35 : 75
  ] : [0, 0, 0, 0, 0];
  skillsChart = new Chart($("skillsChart"), {
    type: "radar",
    data: { labels: ["Overall", "Correctness", "Efficiency", "Naming", "Documentation"], datasets: [{ label: "Latest snapshot", data: featureScores, borderColor: "#26a57d", backgroundColor: "rgba(38,165,125,.15)", pointBackgroundColor: "#26a57d" }] },
    options: { responsive: true, maintainAspectRatio: false, scales: { r: { min: 0, max: 100, ticks: { stepSize: 25, backdropColor: "transparent" }, grid: { color: "#edf0f5" }, angleLines: { color: "#edf0f5" } } }, plugins: { legend: { display: false } } }
  });
}
function drawImportanceChart(importances) {
  if (typeof Chart === "undefined" || !$("importanceChart")) return;
  if (importanceChart) importanceChart.destroy();
  const top = (importances || []).slice(0, 8);
  importanceChart = new Chart($("importanceChart"), {
    type: "bar",
    data: {
      labels: top.map(x => x.label),
      datasets: [{
        label: "Importance (%)",
        data: top.map(x => x.importance),
        backgroundColor: "#6b5ce7",
        borderRadius: 6
      }]
    },
    options: {
      indexAxis: "y",
      responsive: true,
      maintainAspectRatio: false,
      scales: { x: { beginAtZero: true, grid: { color: "#edf0f5" } }, y: { grid: { display: false } } },
      plugins: { legend: { display: false } }
    }
  });
}
function renderHistory(history) {
  if (!history.length) {
    $("historyRows").innerHTML = `<tr><td colspan="7" class="empty">No submissions yet. Try a practice problem above.</td></tr>`;
    return;
  }
  $("historyRows").innerHTML = [...history].reverse().map(h => `<tr>
    <td><b>${escapeHtml(h.problem)}</b></td><td><b>${h.score}/100</b></td>
    <td><span class="pill">${escapeHtml(h.skill_level)}</span></td>
    <td>${h.passed}/${h.total_tests}</td>
    <td>${escapeHtml(h.integrity_summary || "Clean")}</td>
    <td>${escapeHtml(new Date(h.created_at).toLocaleString())}</td>
    <td>
      <button type="button" class="pill" style="border:0;cursor:pointer" onclick="openDiffModal(${h.id})">Diff</button>
      <a class="pill" href="/api/submissions/${h.id}/report.png" download>PNG</a>
    </td>
  </tr>`).join("");
}
async function refreshDashboard() {
  updateName();
  const d = await api(`/api/dashboard?student_name=${encodeURIComponent(currentName())}`);
  $("totalSubmissions").textContent = d.total_submissions;
  $("averageScore").textContent = d.average_score;
  $("latestSkill").textContent = d.latest ? d.latest.skill_level : "—";
  $("latestTests").textContent = d.latest ? `${d.latest.passed}/${d.latest.total_tests}` : "—";
  const banner = $("nextProblemBanner");
  if (d.next_problem) {
    banner.innerHTML = `
      <div>
        <span class="pill">RECOMMENDED NEXT PROBLEM</span>
        <b style="margin-left:8px">${escapeHtml(d.next_problem.title)} (${escapeHtml(d.next_problem.difficulty)})</b>
        <p class="muted" style="margin-top:4px">${escapeHtml(d.next_problem.reason)}</p>
      </div>
      <button type="button" class="btn btn-primary" id="bannerSolveBtn">Solve Now →</button>
    `;
    banner.classList.remove("hidden");
    $("bannerSolveBtn").addEventListener("click", () => openRecommendedProblem(d.next_problem.id));
  } else {
    banner.classList.add("hidden");
  }
  drawCharts(d.history);
  renderHistory(d.history);
}
async function loadClassAnalytics() {
  const data = await api("/api/class-analytics");
  const lb = data.leaderboard || [];
  $("leaderboardRows").innerHTML = lb.length
    ? lb.map((s, idx) => `<tr>
        <td><b>#${idx + 1}</b></td>
        <td><b>${escapeHtml(s.student_name)}</b></td>
        <td>${s.solved_count}</td>
        <td><b>${s.avg_score}/100</b></td>
        <td>${s.attempts}</td>
      </tr>`).join("")
    : `<tr><td colspan="5" class="empty">No submissions yet.</td></tr>`;

  const ps = data.problem_stats || [];
  $("problemStatsRows").innerHTML = ps.length
    ? ps.map(p => `<tr>
        <td><b>${escapeHtml(p.title)}</b></td>
        <td><span class="diff-badge diff-${escapeHtml(p.difficulty)}">${escapeHtml(p.difficulty)}</span></td>
        <td>${p.attempts ? `${p.avg_pass_pct}%` : "—"}</td>
        <td>${p.attempts}</td>
      </tr>`).join("")
    : `<tr><td colspan="4" class="empty">No problems found.</td></tr>`;
}
async function loadModelInfo() {
  const info = await api("/api/model-info");
  $("modelAccuracy").textContent = info.demo_test_accuracy === null ? "—" : `${info.demo_test_accuracy}%`;
  $("dbRecordCount").textContent = info.training_records ?? "—";
  $("dbProblemCount").textContent = info.database?.problem_count ?? "—";
  $("modelNote").textContent = info.note;
  drawImportanceChart(info.feature_importances || []);
}
async function handleAddProblem(e) {
  e.preventDefault();
  const tests = [{ input: $("t1In").value, expected: $("t1Out").value }];
  if ($("t2In").value.trim() && $("t2Out").value.trim()) {
    tests.push({ input: $("t2In").value, expected: $("t2Out").value });
  }
  try {
    const res = await api("/api/problems", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        title: $("newProbTitle").value,
        difficulty: $("newProbDiff").value,
        topic: $("newProbTopic").value,
        description: $("newProbDesc").value,
        starter: $("newProbStarter").value,
        solution: $("newProbSolution").value,
        solution_explanation: $("newProbExp").value,
        tests
      })
    });
    $("addProblemForm").reset();
    $("difficultyFilter").value = "All";
    await loadProblems();
    await loadClassAnalytics();
    await loadModelInfo();
    $("problemSelect").value = res.problem.id;
    showProblem();
    loadStarter();
    toast(`Added "${res.problem.title}" to SQLite problem bank!`);
  } catch (err) {
    toast(err.message);
  }
}
document.addEventListener("DOMContentLoaded", async () => {
  document.addEventListener("visibilitychange", () => {
    if (document.hidden && $("codeEditor").value.trim().length > 0) {
      tabSwitchCount += 1;
      updateIntegrityBadge();
    }
  });
  $("codeEditor").addEventListener("paste", (e) => {
    const pasted = (e.clipboardData || window.clipboardData)?.getData("text") || "";
    if (pasted.length >= 60) {
      largePasteCount += 1;
      updateIntegrityBadge();
    }
  });
  $("closeDiffModal").addEventListener("click", () => $("diffModal").classList.add("hidden"));
  $("diffModal").addEventListener("click", (e) => {
    if (e.target === $("diffModal")) $("diffModal").classList.add("hidden");
  });

  $("studentName").addEventListener("input", updateName);
  $("studentName").addEventListener("change", () => refreshDashboard().catch(e => toast(e.message)));
  $("difficultyFilter").addEventListener("change", populateProblemDropdown);
  $("problemSelect").addEventListener("change", showProblem);
  $("loadStarter").addEventListener("click", loadStarter);
  $("nextHintBtn").addEventListener("click", revealNextHint);
  $("toggleSolutionBtn").addEventListener("click", toggleProblemSolution);
  $("toggleTimerBtn").addEventListener("click", toggleTimer);
  $("runCustomBtn").addEventListener("click", runCustomInput);
  $("runRefBtn").addEventListener("click", runReferenceOnCustomInput);
  $("submitCode").addEventListener("click", submitCode);
  $("addProblemForm").addEventListener("submit", handleAddProblem);
  $("refreshButton").addEventListener("click", () => refreshDashboard().catch(e => toast(e.message)));
  $("refreshClassBtn").addEventListener("click", () => loadClassAnalytics().catch(e => toast(e.message)));
  $("retrainButton").addEventListener("click", async () => {
    try {
      const res = await api("/api/retrain", { method: "POST" });
      await loadModelInfo();
      toast(`Model retrained on ${res.training_records} real DB records (${res.demo_test_accuracy}% accuracy).`);
    } catch (e) {
      toast(e.message);
    }
  });
  try {
    await loadProblems();
    await refreshDashboard();
    await loadClassAnalytics();
    await loadModelInfo();
  } catch (err) {
    toast(`Could not load the app: ${err.message}`);
  }
});
