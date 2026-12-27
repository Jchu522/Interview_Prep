'use strict';
/* AI interviews. Shares the workspace (editor, results, chat) with app.js. */

let interviewCatalog = [];
let timer = null;

function stopTimer() { clearInterval(timer); timer = null; }

function drawInterviews(items) {
  if (items) interviewCatalog = items;
  document.title = "AI interviews";
  show("interviews");
  const shown = interviewCatalog.filter((i) => !$("only-api").checked || i.tags.includes("API integration"));
  $("interview-list").replaceChildren(...shown.map((i) => el("li", {}, el("a", { href: `#/i/${i.id}` },
    el("span", {}, i.title, el("div", { className: "tags", textContent: `${i.tags.join(", ")} · ${i.phases} phases · about ${i.minutes} min` })),
    el("span", { className: i.active ? "" : "muted", textContent: i.active ? "In progress" : i.best == null ? "" : `Best ${i.best}%` }),
    el("span", { className: "diff " + i.difficulty, textContent: i.difficulty })))));
}
$("only-api").addEventListener("input", () => drawInterviews());

function openInterview(data) {
  current = { interview: true, problem: data.problem, session: null, reports: data.reports, chat: [], results: null };
  document.title = data.problem.title;
  show("work");
  setWorkspace("interview");
  drawLobby(data);
}

function solo(on) {
  $("work").classList.toggle("solo", on);
  $("coding").hidden = $("tutor").hidden = on;
}

const button = (textContent, onclick, className = "") => el("button", { type: "button", textContent, onclick, className });

/* ---------- Before the interview ---------- */
function drawLobby(data) {
  const p = data.problem, s = data.session;
  solo(true);
  const error = el("p", { className: "fail" });
  const limit = el("select", {}, ...[30, 45, 60, 90, 0].map((m) => el("option", { value: m, textContent: m ? `${m} minutes` : "No limit", selected: m === p.minutes })));
  const ai = el("input", { type: "checkbox", checked: !helper.problem, disabled: !!helper.problem });
  const begin = async (e) => {
    if (s && !confirm("Start again? Your current session for this interview will be lost.")) return;
    e.target.disabled = true;
    try { enter(await api("/api/interview/start", { id: p.id, limit: Number(limit.value), ai: ai.checked })); }
    catch (err) { error.textContent = err.message; e.target.disabled = false; }
  };
  const box = [el("h1", { textContent: p.title }),
    el("p", { className: "meta" }, el("span", { className: p.difficulty, textContent: p.difficulty }), ` · ${p.tags.join(", ")} · ${p.total} phases`),
    el("div", { className: "md", innerHTML: markdown(p.intro) })];
  if (s) {
    const left = s.remaining == null ? "No time limit" : s.remaining ? `${Math.ceil(s.remaining / 60)} min left` : "Time's up";
    box.push(el("div", { className: "question" }, el("h2", { textContent: "Interview in progress" }),
      el("p", { textContent: `Phase ${s.phase + 1} of ${p.total}. ${left}.` }), button("Continue", () => enter(data), "primary")));
  }
  box.push(el("div", { className: "options" }, el("label", {}, "Time limit ", limit), el("label", {}, ai, " Allow the AI assistant"),
    button(s ? "Start again" : "Start interview", begin, s ? "" : "primary")), error,
    el("h2", { textContent: "How you're scored" }),
    el("table", { className: "report" }, el("tbody", {}, ...[
      ["Correctness", "50%", "Phases passed. Every test in a phase has to pass."],
      ["Technical understanding", "20%", "Your answers to the question after each phase."],
      ["Code quality", "15%", "How clear and maintainable your code is."],
      ["AI collaboration", "15%", "How well you guide and check the assistant. Not counted if you don't use it."],
    ].map((r) => el("tr", {}, ...r.map((c) => el("td", { textContent: c })))))));
  if (data.reports.length) {
    box.push(el("h2", { textContent: "Past attempts" }), ...data.reports.map((r) => el("details", {},
      el("summary", { textContent: `${r.score}% · ${new Date(r.finished * 1000).toLocaleDateString()} · ${r.passed} of ${r.total} phases` }), ...reportParts(r))));
  }
  $("statement").replaceChildren(...box);
  $("work").scrollTop = 0;
}

/* ---------- During the interview ---------- */
function enter(data) {
  Object.assign(current, { problem: data.problem, session: data.session, chat: data.session.chat, reports: data.reports });
  const s = data.session;
  current.draft = s.stage === "question" ? sessionStorage.getItem("draft-" + data.problem.id) || "" : "";
  solo(false);
  $("tutor").hidden = !s.ai;
  $("work").classList.toggle("no-ai", !s.ai);
  setCode(s.code);
  editor.refresh();
  $("saved").textContent = "";
  $("results").replaceChildren(el("p", { className: "muted", textContent: "Run the examples with Ctrl+Enter. Submitting checks this phase and all the earlier ones." }));
  drawChat();
  drawQuick();
  drawPhases();
  if (s.stage === "done") return finishInterview(); // Every phase passed, but scoring didn't finish.
  startTimer(s.remaining);
  if (s.remaining !== 0) loadQuestion(current);
}

function startTimer(seconds) {
  stopTimer();
  const here = current, end = seconds == null ? null : Date.now() + seconds * 1000;
  const tick = () => {
    if (current !== here || !here.session) return stopTimer();
    const node = $("timer");
    if (end == null) { if (node) node.textContent = "No time limit"; return; }
    const left = Math.max(0, Math.round((end - Date.now()) / 1000));
    if (node) {
      node.textContent = left ? `${Math.floor(left / 60)}:${String(left % 60).padStart(2, "0")} left` : "Time's up";
      node.classList.toggle("low", left < 300);
    }
    if (!left) { stopTimer(); finishInterview(); }
  };
  tick();
  if (end != null) timer = setInterval(tick, 1000);
}

function drawPhases() {
  const p = current.problem, s = current.session, coding = s.stage === "code";
  const old = $("timer")?.textContent || "";
  const box = [el("div", { className: "session" }, el("span", { id: "timer", textContent: old }),
    button("End interview", () => { if (confirm("End the interview and get your score?")) finishInterview(); }))];
  if (s.stage === "question") box.push(questionCard());
  box.push(el("h1", { textContent: p.title }), el("div", { className: "md", innerHTML: markdown(p.intro) }));
  if (p.support) box.push(el("details", {}, el("summary", { textContent: "Provided code (already available to yours)" }), el("pre", { textContent: p.support })));
  [...p.phases.entries()].reverse().forEach(([i, phase]) => {
    const parts = [el("div", { className: "md", innerHTML: markdown(phase.text) }),
      ...phase.examples.map((code, n) => el("div", { className: "example" }, el("pre", { textContent: code }), el("span", { textContent: "gives " }), JSON.stringify(phase.expected[n])))];
    const title = `Phase ${i + 1} of ${p.total}: ${phase.title}`;
    box.push(i === s.phase ? el("section", { className: "phase" }, el("h2", { textContent: title }), ...parts)
      : el("details", { className: "phase" }, el("summary", { textContent: title + " (passed)" }), ...parts));
  });
  $("statement").replaceChildren(...box);
  $("statement").scrollTop = 0;
  $("submit").disabled = $("run").disabled = !coding;
  editor.setOption("readOnly", !coding);
}

function questionCard() {
  const here = current, qa = here.session.qa.at(-1);
  const card = el("div", { className: "question" }, el("h2", { textContent: "Phase passed. Now a question" }));
  if (!qa.question) {
    card.append(el("p", { className: "muted", textContent: `${helper.name} is reading your code…` }));
    return card;
  }
  const error = el("p", { className: "fail" });
  const text = el("textarea", { rows: 6, value: here.draft || "", ariaLabel: "Your answer" });
  text.oninput = () => { here.draft = text.value; sessionStorage.setItem("draft-" + here.problem.id, text.value); };
  const send = button("Send answer", async () => {
    send.disabled = true;
    try {
      const data = await api("/api/interview/answer", { id: here.problem.id, answer: text.value });
      here.draft = "";
      sessionStorage.removeItem("draft-" + here.problem.id);
      if (current !== here) return;
      Object.assign(here, { problem: data.problem, session: { ...data.session, chat: here.chat } });
      if (data.session.stage === "done") finishInterview();
      else {
        here.results = null;
        $("results").replaceChildren(el("p", { className: "muted", textContent: `Phase ${data.session.phase + 1} is open. Build on the code you have.` }));
        drawPhases();
        startTimer(data.session.remaining);
      }
    } catch (err) { error.textContent = err.message; send.disabled = false; }
  }, "primary");
  card.append(el("p", { innerHTML: inline(qa.question) }), text, send, error);
  return card;
}

/* Called by app.js after a submission passes. Also used when a session is reopened at the question stage. */
async function phasePassed(here) {
  try {
    const waiting = await api("/api/interview/" + here.problem.id);
    if (current !== here || !waiting.session) return;
    here.session = waiting.session;
    drawPhases();
    startTimer(waiting.session.remaining);
    await loadQuestion(here);
  } catch (err) {
    if (current === here) $("results").prepend(el("p", { className: "fail", textContent: err.message }));
  } finally {
    if (current === here) $("run").disabled = $("submit").disabled = here.session?.stage !== "code";
  }
}

async function loadQuestion(here) {
  if (here.session.stage !== "question" || here.session.qa.at(-1).question) return;
  const data = await api("/api/interview/question", { id: here.problem.id, model: $("model").value });
  if (current !== here || !data.session) return;
  here.session = data.session;
  drawPhases();
  startTimer(data.session.remaining);
}

/* ---------- After the interview ---------- */
async function finishInterview() {
  const here = current;
  if (here.finishing) return;
  here.finishing = true;
  chatRequest?.abort();
  clearTimeout(saveTimer);
  saveTimer = null;
  stopTimer();
  solo(true);
  $("statement").replaceChildren(el("h1", { textContent: here.problem.title }), el("p", { className: "muted", textContent: "Scoring your interview…" }));
  try {
    const data = await api("/api/interview/finish", { id: here.problem.id, code: editor.getValue(), draft: here.draft, model: $("model").value });
    here.session = null;
    here.draft = "";
    sessionStorage.removeItem("draft-" + here.problem.id);
    if (current !== here) return;
    here.reports = data.reports;
    $("statement").replaceChildren(el("h1", { textContent: `${here.problem.title}: ${data.reports[0].score}%` }), ...reportParts(data.reports[0]),
      el("div", { className: "options" }, button("Try again", () => route()), button("All interviews", () => { location.hash = "#/interviews"; })));
  } catch (err) {
    if (current === here) $("statement").replaceChildren(el("h1", { textContent: here.problem.title }), el("p", { className: "fail", textContent: err.message }), button("Try scoring again", finishInterview, "primary"));
  }
  here.finishing = false;
}

function reportParts(r) {
  const row = (name, key, note) => el("tr", {}, el("th", { scope: "row", textContent: name }),
    el("td", { textContent: r.scores[key] == null ? "Not scored" : r.scores[key] + "%" }), el("td", { innerHTML: inline(r.scores[key] == null ? "Not counted in your score." : note) }));
  const list = (title, items) => items.length ? [el("h2", { textContent: title }), el("ul", {}, ...items.map((t) => el("li", { innerHTML: inline(t) })))] : [];
  const out = [el("p", { className: "muted", textContent: `${r.passed} of ${r.total} phases passed in ${r.minutes} min` }),
    el("table", { className: "report" }, el("tbody", {},
      row("Correctness", "correctness", `${r.passed} of ${r.total} phases passed.`), row("Technical understanding", "understanding", r.notes.understanding),
      row("Code quality", "quality", r.notes.quality), row("AI collaboration", "collaboration", r.notes.collaboration))),
    ...list("What went well", r.strengths), ...list("What to work on", r.improvements)];
  if (r.qa.length) out.push(el("details", {}, el("summary", { textContent: "Your answers" }), ...r.qa.map((x) => el("div", {}, el("p", {}, el("strong", { innerHTML: inline(x.question || "Question not shown") })), el("p", { textContent: x.answer || "Not answered" })))));
  out.push(el("details", {}, el("summary", { textContent: "Your final code" }), el("pre", { textContent: r.code })));
  return out;
}
