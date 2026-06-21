const $ = (selector, root = document) => root.querySelector(selector);
const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];

const form = $("#career-form");
const intakeView = $("#intake-view");
const dashboardView = $("#dashboard-view");
const analysisStage = $("#analysis-stage");
const results = $("#results");
const resumeText = $("#resume-text");
let questions = [];
let questionIndex = 0;

const stories = {
  analyst: {
    current: "Business Analyst",
    target: "Data Scientist",
    years: "2",
    resume: "Aarav Mehta\nBusiness Analyst with 2 years of experience. Built SQL dashboards used by 40+ stakeholders, automated weekly reporting in Python and reduced manual work by 6 hours per week. Ran an A/B analysis for onboarding changes. Familiar with pandas, scikit-learn and data visualization.",
  },
  engineer: {
    current: "Computer Science Student",
    target: "Software Engineer",
    years: "0",
    resume: "Maya Sharma\nFinal-year computer science student. Built three full-stack projects using React and Python, contributed four fixes to an open-source project, and led a team of four at a university hackathon. Comfortable with Git, REST APIs, SQL, testing, and basic AWS deployment.",
  },
};

function updateCount() {
  $("#char-count").textContent = resumeText.value.length.toLocaleString();
}

resumeText.addEventListener("input", updateCount);
updateCount();

$$('.demo-chip').forEach((button) => {
  button.addEventListener('click', () => {
    const story = stories[button.dataset.demo];
    $("#current-role").value = story.current;
    $("#target-role").value = story.target;
    $("#experience").value = story.years;
    resumeText.value = story.resume;
    updateCount();
    showToast("Demo story loaded — make it yours.");
  });
});

function formPayload() {
  return {
    current_role: $("#current-role").value.trim(),
    target_role: $("#target-role").value.trim(),
    experience_years: Number($("#experience").value),
    weekly_hours: Number($("#hours").value),
    timeline_weeks: Number($("#timeline").value),
    resume_text: resumeText.value,
    goal: "Become interview-ready with portfolio evidence",
    mode: "demo",
  };
}

const fallbackReport = (payload) => ({
  request_id: "cp_preview01",
  candidate_name: (payload.resume_text.split("\n")[0] || "Future Builder").split(" ")[0],
  target_role: payload.target_role,
  readiness_score: 68,
  readiness_delta: 16,
  headline: `You are closer to ${payload.target_role} than your résumé currently proves.`,
  summary: `Your fastest path is not another broad course. It is an ${payload.timeline_weeks}-week evidence sprint that turns your strongest transferable skills into visible, interview-ready proof.`,
  strengths: [`Transferable experience from ${payload.current_role}`, "A concrete target and realistic weekly commitment", "Existing outcomes that can become strong interview stories"],
  gaps: [
    { skill: "Machine learning", current: 48, target: 80, priority: "Critical", why: "Core model design and evaluation signal" },
    { skill: "Statistics & experiments", current: 55, target: 76, priority: "High", why: "Turns analysis into credible decisions" },
    { skill: "MLOps & deployment", current: 37, target: 68, priority: "Critical", why: "Separates notebooks from production systems" },
    { skill: "Outcome storytelling", current: 62, target: 78, priority: "High", why: "Makes your evidence memorable in interviews" },
  ],
  sprint: [
    { week: 1, title: "Map the evidence baseline", outcome: "Finish one diagnostic and publish your gap log", hours: 3, status: "Start here" },
    { week: 2, title: "Build proof in experiments", outcome: "Ship a compact case study with decisions", hours: 4, status: "Queued" },
    { week: 3, title: "Create the portfolio anchor", outcome: "Deploy a focused working product", hours: 6, status: "Queued" },
    { week: 4, title: "Run the feedback loop", outcome: "Record two mocks and rewrite weak stories", hours: 4, status: "Queued" },
  ],
  portfolio_project: { name: "Decision Lab — Experiment Intelligence Copilot", brief: "Build a focused product that proves technical depth, business judgment, and end-to-end ownership in one coherent story.", deliverable: "Deployed analysis app with model card and impact memo", signals: ["Problem framing", "Technical depth", "Measured outcome", "Clear trade-offs"] },
  interview_questions: ["A model improves AUC but hurts calibration. How would you decide whether to ship it?", "Design an experiment for a recommendation change with network effects.", "Tell me about a time messy data changed your original conclusion."],
  agent_trace: [
    { agent: "Profile Scout", action: "Mapped transferable evidence", tool: "secure_resume_reader", duration_ms: 620 },
    { agent: "Market Radar", action: "Retrieved target-role signals", tool: "career_market_mcp", duration_ms: 810 },
    { agent: "Gap Analyst", action: "Scored the evidence matrix", tool: "evidence_matrix", duration_ms: 540 },
    { agent: "Pathfinder", action: "Optimized the weekly sprint", tool: "constraint_planner", duration_ms: 490 },
    { agent: "Challenge Coach", action: "Built realistic mocks", tool: "question_bank", duration_ms: 360 },
  ],
  safety_notes: ["Resume processed in memory; raw text is not stored.", "Direct identifiers are redacted before agent analysis.", "No external action is taken without explicit confirmation."],
  mode: "demo",
});

async function getReport(payload) {
  try {
    const response = await fetch("/api/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-Career-Session": crypto.randomUUID() },
      body: JSON.stringify(payload),
    });
    if (!response.ok) throw new Error(`Analysis failed (${response.status})`);
    return await response.json();
  } catch (error) {
    console.info("Using resilient on-device preview:", error.message);
    return fallbackReport(payload);
  }
}

function wait(ms) { return new Promise((resolve) => setTimeout(resolve, ms)); }

async function animatePipeline(reportPromise) {
  const stages = [
    ["Mapping your transferable evidence…", "Extracting strengths"],
    ["Reading the target-role signal map…", "Consulting MCP tools"],
    ["Ranking the gaps that actually matter…", "Scoring evidence"],
    ["Fitting the plan to your real week…", "Optimizing constraints"],
    ["Pressure-testing your interview story…", "Building challenges"],
  ];
  const nodes = $$("#pipeline > div");
  for (let index = 0; index < nodes.length; index += 1) {
    nodes.forEach((node, nodeIndex) => {
      node.classList.toggle("active", nodeIndex === index);
      if (nodeIndex < index) node.classList.add("done");
    });
    $("#analysis-title").textContent = stages[index][0];
    $("small", nodes[index]).textContent = stages[index][1];
    $("b", nodes[index]).textContent = "•••";
    await wait(index === 0 ? 650 : 520);
    $("b", nodes[index]).textContent = "✓";
  }
  const report = await reportPromise;
  await wait(250);
  renderReport(report);
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const payload = formPayload();
  intakeView.classList.add("hidden");
  $("#how").classList.add("hidden");
  $("#architecture").classList.add("hidden");
  dashboardView.classList.remove("hidden");
  analysisStage.classList.remove("hidden");
  results.classList.add("hidden");
  window.scrollTo({ top: 0, behavior: "instant" });
  const reportPromise = getReport(payload);
  await animatePipeline(reportPromise);
});

function esc(value) {
  return String(value ?? "").replace(/[&<>'"]/g, (char) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", "'": "&#39;", '"': "&quot;" }[char]));
}

function renderReport(report) {
  analysisStage.classList.add("hidden");
  results.classList.remove("hidden");
  $("#request-id").textContent = report.request_id;
  $("#result-greeting").textContent = `${report.candidate_name}, your path is clear.`;
  $("#result-summary").textContent = report.summary;
  $("#score-number").textContent = report.readiness_score;
  $("#score-delta").textContent = `+${report.readiness_delta}`;
  $("#score-ring").style.setProperty("--score", report.readiness_score);
  $("#hours-badge").textContent = `${$("#hours").value}h / week`;

  $("#gaps-list").innerHTML = report.gaps.map((gap) => `
    <div class="gap-row">
      <div class="gap-info"><strong>${esc(gap.skill)}</strong><span>${esc(gap.priority)}</span><p>${esc(gap.why)}</p></div>
      <div class="gap-track"><i style="width:${Number(gap.current)}%"></i><em style="left:${Number(gap.target)}%"></em></div>
      <div class="gap-scores"><span>Current evidence · ${Number(gap.current)}</span><span>Role signal · ${Number(gap.target)}</span></div>
    </div>`).join("");

  $("#strengths-list").innerHTML = report.strengths.map((item) => `<li>${esc(item)}</li>`).join("");
  $("#sprint-list").innerHTML = report.sprint.map((item) => `
    <div class="sprint-item"><span>WEEK ${Number(item.week).toString().padStart(2, "0")}</span><h3>${esc(item.title)}</h3><p>${esc(item.outcome)}</p><div><b>${Number(item.hours)} focused hours</b><i>${esc(item.status)}</i></div></div>`).join("");

  $("#project-name").textContent = report.portfolio_project.name;
  $("#project-brief").textContent = report.portfolio_project.brief;
  $("#project-deliverable").textContent = report.portfolio_project.deliverable;
  $("#signal-tags").innerHTML = report.portfolio_project.signals.map((item) => `<span>${esc(item)}</span>`).join("");

  questions = report.interview_questions;
  questionIndex = 0;
  $("#interview-question").textContent = questions[0];
  $("#trace-list").innerHTML = report.agent_trace.map((item) => `
    <div class="trace-list-row"><span>✓</span><p><b>${esc(item.agent)}</b>${esc(item.action)}</p><small>${esc(item.tool)}<br>${Number(item.duration_ms)}ms</small></div>`).join("");
  $("#safety-list").innerHTML = report.safety_notes.map((item) => `<li>✓ ${esc(item)}</li>`).join("");
  window.scrollTo({ top: 0, behavior: "smooth" });
}

$("#next-question").addEventListener("click", () => {
  if (!questions.length) return;
  questionIndex = (questionIndex + 1) % questions.length;
  $("#interview-question").textContent = questions[questionIndex];
});

$("#back-button").addEventListener("click", () => {
  dashboardView.classList.add("hidden");
  intakeView.classList.remove("hidden");
  $("#how").classList.remove("hidden");
  $("#architecture").classList.remove("hidden");
  window.scrollTo({ top: 0, behavior: "smooth" });
});

$("#print-button").addEventListener("click", () => window.print());

function showToast(message) {
  const toast = $("#toast");
  toast.textContent = message;
  toast.classList.add("show");
  setTimeout(() => toast.classList.remove("show"), 2100);
}

