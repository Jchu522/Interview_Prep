"use strict";
const $ = (id) => document.getElementById(id);

function el(tag, props = {}, ...kids) {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...kids);
  return node;
}

async function api(path, body) {
  const options = body && {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  };
  let res;
  try { res = await fetch(path, options); }
  catch { throw new Error("Can't reach the app. Is the window it was started from still open?"); }
  const data = await res.json();
  if (!res.ok) throw new Error(data.error || "Something went wrong.");
  return data;
}

/* ---------- Markdown (escaped first, so model output can't inject HTML) ---------- */
const escapeHtml = (s) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

function inline(text) {
  return text.split(/(`[^`]+`)/).map((part) => {
    if (part.length > 2 && part.startsWith("`") && part.endsWith("`")) return `<code>${escapeHtml(part.slice(1, -1))}</code>`;
    return escapeHtml(part)
      .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
      .replace(/(^|[^\w*])\*([^*\s](?:[^*]*[^*\s])?)\*(?![\w*])/g, "$1<em>$2</em>");
  }).join("");
}

function markdown(source) {
  const out = [];
  let para = [], list = null, code = null;
  const flush = () => {
    if (para.length) out.push(`<p>${para.map(inline).join("<br>")}</p>`);
    if (list) out.push(`<${list.tag}${list.start > 1 ? ` start="${list.start}"` : ""}>${list.items.map((i) => `<li>${inline(i)}</li>`).join("")}</${list.tag}>`);
    para = []; list = null;
  };
  for (const line of source.split("\n")) {
    if (/^\s*```/.test(line)) {
      if (code) { out.push(`<pre><code>${escapeHtml(code.join("\n"))}</code></pre>`); code = null; }
      else { flush(); code = []; }
      continue;
    }
    if (code) { code.push(line); continue; }
    const heading = line.match(/^#{1,6}\s+(.*)/);
    const item = line.match(/^\s*(?:[-*]|(\d+)[.)])\s+(.*)/);
    if (heading) { flush(); out.push(`<h3>${inline(heading[1])}</h3>`); }
    else if (item) {
      const tag = item[1] ? "ol" : "ul";
      if (para.length || (list && list.tag !== tag)) flush();
      list ??= { tag, start: Number(item[1] || 1), items: [] };
      list.items.push(item[2]);
    }
    else if (!line.trim()) { flush(); }
    else if (list && /^\s+/.test(line)) { list.items[list.items.length - 1] += " " + line.trim(); }
    else { if (list) flush(); para.push(line); }
  }
  flush();
  if (code) out.push(`<pre><code>${escapeHtml(code.join("\n"))}</code></pre>`);
  return out.join("");
}

/* ---------- AI helper ---------- */
let helper = { name: "Claude", models: [], problem: null }; // Filled in from /api/ai before the first page is drawn.
async function loadHelper() {
  helper = await api("/api/ai");
  $("model").replaceChildren(...helper.models.map((m) => el("option", { value: m, textContent: m[0].toUpperCase() + m.slice(1) })));
  $("model").hidden = !helper.models.length;
  restoreChoice("model");
  $("complexity").title = `${helper.name} works out the time and space complexity of your code`;
}

/* ---------- Theme ---------- */
function setTheme(theme) {
  document.documentElement.style.colorScheme = theme;
  $("theme").textContent = theme === "dark" ? "Light mode" : "Dark mode";
}
let theme = localStorage.getItem("theme") === "light" ? "light" : "dark";
setTheme(theme);
$("theme").onclick = () => { theme = theme === "dark" ? "light" : "dark"; localStorage.setItem("theme", theme); setTheme(theme); };

/* ---------- Home ---------- */
let catalog = { topics: [], problems: [] };
let openTopics = null; // Names of the expanded sections, remembered between visits.
try { openTopics = new Set(JSON.parse(localStorage.getItem("topics"))); } catch { /* Start fresh. */ }
if (!localStorage.getItem("topics")) openTopics = null;

function problemRow(p) {
  const label = p.solved ? "Solved. Click to mark as not solved" : (p.attempts ? "Tried. " : "") + "Click to mark as solved";
  const mark = el("button", { type: "button", title: label, ariaLabel: `${p.title}: ${label}`, textContent: p.solved ? "✓" : p.attempts ? "•" : "",
    className: "mark" + (p.solved ? " done" : p.attempts ? " tried" : "") });
  mark.onclick = async () => {
    mark.disabled = true;
    try { await api("/api/mark", { id: p.id, solved: !p.solved }); p.solved = !p.solved; if (!p.solved) p.due = null; drawHome(); }
    catch (err) { mark.disabled = false; alert(err.message); }
  };
  return el("li", { className: p.solved ? "solved" : "" }, mark, el("a", { href: `#/p/${p.id}` },
    el("span", { textContent: (p.number ? p.number + ". " : "") + p.title }),
    el("span", { className: "diff " + p.difficulty, textContent: p.difficulty })));
}

function drawHome() {
  const all = catalog.problems, solved = all.filter((p) => p.solved).length;
  $("solved-count").textContent = solved;
  $("progress-line").textContent = `of ${all.length} solved`;
  let at = 0;
  const arcs = [];
  $("levels").replaceChildren(...["Easy", "Medium", "Hard"].map((name) => {
    const level = all.filter((p) => p.difficulty === name), done = level.filter((p) => p.solved).length;
    const end = at + 360 * done / (all.length || 1);
    arcs.push(`var(--${name}) ${at}deg ${end}deg`);
    at = end;
    return el("div", {}, el("span", { className: name, textContent: name }), `${done}/${level.length}`);
  }));
  $("ring").style.background = `conic-gradient(${arcs.join(", ")}, var(--line) ${at}deg)`;
  const due = all.filter((p) => p.solved && p.due && p.due * 1000 <= Date.now());
  $("due").hidden = !due.length;
  $("due-list").replaceChildren(...due.map(problemRow));

  const find = $("search").value.trim().toLowerCase(), level = $("difficulty").value;
  const filtering = !!(find || level || $("unsolved").checked);
  const sections = catalog.topics.map((topic) => {
    const inTopic = all.filter((p) => p.topic === topic);
    const shown = inTopic.filter((p) => (!level || p.difficulty === level) && (!$("unsolved").checked || !p.solved)
      && `${p.number} ${p.title}`.toLowerCase().includes(find));
    if (!shown.length) return null;
    const done = inTopic.filter((p) => p.solved).length;
    openTopics ??= new Set(done < inTopic.length ? [topic] : []);
    if (!openTopics.size && !localStorage.getItem("topics") && done < inTopic.length) openTopics.add(topic);
    const section = el("details", { className: "topic card", open: filtering || openTopics.has(topic) },
      el("summary", {}, el("h2", { textContent: topic }), el("span", { className: "count", textContent: `${done}/${inTopic.length}` }),
        el("progress", { value: done, max: inTopic.length, ariaLabel: `${topic}: problems solved` })),
      el("ul", { className: "problems" }, ...shown.map(problemRow)));
    section.querySelector("summary").onclick = () => {
      if (filtering) return; // Filters open every section; that shouldn't be remembered.
      if (section.open) openTopics.delete(topic); else openTopics.add(topic); // The click is about to flip it.
      localStorage.setItem("topics", JSON.stringify([...openTopics]));
    };
    return section;
  }).filter(Boolean);
  $("topics").replaceChildren(...(sections.length ? sections : [el("p", { className: "muted", textContent: "No problems match." })]));
}
for (const id of ["search", "difficulty", "unsolved"]) $(id).addEventListener("input", drawHome);

/* ---------- Workspace ---------- */
let current = null;      // { problem, chat, results }
let loading = false;     // true while code is set by the app, not typed
let saveTimer = null;
let chatRequest = null;  // AbortController while the tutor is answering

const editor = CodeMirror($("editor"), {
  mode: "python", theme: "app", lineNumbers: true, indentUnit: 4, matchBrackets: true, autoCloseBrackets: true,
  extraKeys: {
    "Ctrl-Enter": () => run(false), "Shift-Ctrl-Enter": () => run(true),
    "Cmd-Enter": () => run(false), "Shift-Cmd-Enter": () => run(true),
    "Ctrl-/": "toggleComment", "Cmd-/": "toggleComment",
    Tab: (cm) => cm.somethingSelected() ? cm.indentSelection("add") : cm.execCommand("insertSoftTab"),
    "Shift-Tab": "indentLess",
  },
});
editor.on("change", () => {
  if (loading || !current) return;
  $("saved").textContent = "";
  clearTimeout(saveTimer);
  saveTimer = setTimeout(saveCode, 700);
});

// Interviews, web apps and problems share the workspace but have separate endpoints.
const base = (item) => item.interview ? "/api/interview" : item.webapp ? "/api/webapp" : "/api";
const mainDoc = editor.getDoc(); // Web apps swap in one document per file.
const typed = (item) => item.webapp ? { files: webFiles(item) } : { code: editor.getValue() };

async function save(item, fields) {
  try { await api(base(item) + "/save", { id: item.problem.id, ...fields }); return true; }
  catch (err) { $("saved").textContent = "Not saved: " + err.message; return false; }
}
// Finished interviews are read-only.
const canEdit = () => !current.interview || !!current.session;

async function saveCode() {
  clearTimeout(saveTimer);
  saveTimer = null;
  if (current && canEdit() && await save(current, typed(current))) $("saved").textContent = "Saved";
}

function setCode(code) {
  loading = true;
  editor.setValue(code);
  editor.clearHistory();
  loading = false;
}

function drawStatement(p) {
  const box = $("statement");
  const meta = el("p", { className: "meta" }, el("span", { className: p.difficulty, textContent: p.difficulty }), ` · ${p.topic}`);
  if (p.url) meta.append(" · ", el("a", { href: p.url, target: "_blank", rel: "noreferrer", textContent: "Open on LeetCode" }));
  box.replaceChildren(el("h1", { textContent: (p.number ? p.number + ". " : "") + p.title }), meta,
    el("div", { className: "md", innerHTML: markdown(p.statement) }), el("h2", { textContent: "Examples" }));
  for (const t of p.examples) {
    const ex = el("div", { className: "example" });
    p.params.forEach((name, i) => ex.append(el("div", {}, el("span", { textContent: name + " = " }), JSON.stringify(t.args[i]))));
    ex.append(el("div", {}, el("span", { textContent: "returns " }), JSON.stringify(t.expected)));
    box.append(ex);
  }
  box.scrollTop = 0;
}

async function run(submit) {
  if (!current || $("run").disabled) return;
  if (current.webapp) return submit && current.problem.steps.length ? checkStep() : runApp();
  const here = current;
  $("run").disabled = $("submit").disabled = true;
  $("results").replaceChildren(el("p", { className: "muted", textContent: "Running…" }));
  try {
    if (saveTimer) await saveCode();
    const r = await api(base(here) + "/run", { id: here.problem.id, code: editor.getValue(), submit });
    here.results = r;
    if (current === here) drawResults(r, submit);
    if (r.phase_passed) phasePassed(here);
  } catch (err) {
    if (current === here) $("results").replaceChildren(el("p", { className: "fail", textContent: err.message }));
  } finally {
    $("run").disabled = $("submit").disabled = false;
  }
}

function drawResults(r, submit) {
  const box = $("results");
  const text = r.phase_passed ? `Phase passed. All ${r.total} tests passed` : r.fatal ? "Your code didn't load"
    : r.ok ? (submit ? `Solved. All ${r.total} tests passed` : `All ${r.total} examples passed. Submit to check every test.`)
    : `${r.passed} of ${r.total} tests passed`;
  box.replaceChildren(el("p", { className: "verdict " + (r.ok ? "pass" : "fail"), textContent: text }));
  if (r.fatal) box.append(el("pre", { textContent: r.fatal }));
  if (r.stdout) box.append(el("pre", { textContent: r.stdout }));
  let opened = false;
  for (const t of [...r.results].sort((a, b) => a.ok - b.ok)) {  // Failed tests first.
    const io = el("dl", { className: "io" });
    const row = (k, v) => io.append(el("dt", { textContent: k }), el("dd", { textContent: v }));
    t.args.forEach((a, i) => row(current.problem.params[i], a));
    row("Expected", t.expected);
    if ("got" in t) row("Yours", t.got);
    if (t.error) row("Error", t.error);
    if (t.stdout) row("Printed", t.stdout);
    const d = el("details", { open: !t.ok && !opened }, el("summary", {},
      el("span", { className: t.ok ? "pass" : "fail", textContent: t.ok ? "Passed" : "Failed" }),
      ` · Test ${t.index + 1}` + (t.ms == null ? "" : ` · ${t.ms} ms`)), io);
    if (!t.ok) opened = true;
    box.append(d);
  }
  box.scrollTop = 0;
}

function resultsForTutor(r) {
  if (!r) return "Not run yet.";
  if (r.fatal) return "Code failed to load:\n" + r.fatal;
  const failed = r.results.filter((t) => !t.ok).slice(0, 2).map((t) =>
    `Test ${t.index + 1} failed. Input: ${t.args.join(", ")}. Expected: ${t.expected}. ` + (t.error ? `Error: ${t.error}` : `Got: ${t.got}`));
  return [`${r.passed} of ${r.total} tests passed (the code may have been edited since).`, ...failed].join("\n");
}

$("run").onclick = () => run(false);
$("submit").onclick = () => run(true);
$("reset").onclick = () => {
  if (!confirm(current.webapp ? `Replace ${FILES[current.file]} with the starter version?` : "Replace your code with the starter code?")) return;
  if (current.webapp) editor.setValue(current.problem.starter[current.file]);
  else setCode(current.problem.starter);
  saveCode();
};

/* ---------- Complexity ---------- */
$("complexity").onclick = async () => {
  const here = current;
  $("complexity").disabled = true;
  $("complexity-card")?.remove();
  const card = el("div", { id: "complexity-card", className: "question" }, el("p", { className: "muted", textContent: `${helper.name} is reading your code…` }));
  $("results").prepend(card);
  $("results").scrollTop = 0;
  try {
    const c = await api("/api/complexity", { id: here.problem.id, code: editor.getValue(), model: $("model").value });
    const row = (name, value, why) => el("div", { className: "cost" }, el("span", { textContent: name }), el("strong", { textContent: value }), el("p", { innerHTML: inline(why) }));
    card.replaceChildren(row("Time", c.time, c.time_why), row("Space", c.space, c.space_why),
      el("p", {}, el("strong", { className: c.best === "yes" ? "pass" : "warn", textContent: c.best === "yes" ? "As fast as expected. " : "Can be faster. " }), el("span", { innerHTML: inline(c.advice) })),
      el("p", { className: "tags", innerHTML: inline(c.variables) + ` · Worked out by ${helper.name}, so double-check it yourself.` }));
  } catch (err) { card.replaceChildren(el("p", { className: "fail", textContent: err.message })); }
  $("complexity").disabled = false;
};

/* ---------- Tutor ---------- */
const QUICK = {
  hints: ["Give me a hint", "Why is my code failing?", "Review my code", "Show me the solution"],
  interview: ["Start the interview", "Here's my code, any follow-ups?", "I'm done, give me feedback"],
  explain: ["Explain this problem's solution", "Explain my mistake", "What pattern is this?"],
};
const WEB_QUICK = {
  hints: ["Give me a hint", "Why are my checks failing?", "Review my code", "Show me the solution"],
  interview: ["Interview me about this app", "I'm done, give me feedback"],
  explain: ["Explain this step", "Explain my error", "How do real apps do this?"],
};
function restoreChoice(id) {
  const saved = localStorage.getItem(id);
  if ([...$(id).options].some((o) => o.value === saved)) $(id).value = saved; // Otherwise the first option stays chosen.
}
restoreChoice("mode");
for (const id of ["mode", "model"]) {
  $(id).addEventListener("change", () => { localStorage.setItem(id, $(id).value); drawQuick(); });
}
function drawQuick() {
  if (current?.interview) return $("quick").replaceChildren();
  $("quick").replaceChildren(...(current?.webapp ? WEB_QUICK : QUICK)[$("mode").value].map((text) =>
    el("button", { type: "button", textContent: text, disabled: !!chatRequest, onclick: () => ask(text) })));
}

function bubble(m) {
  if (m.role === "user") return el("div", { className: "msg user", textContent: m.text });
  const node = el("div", { className: "msg md", innerHTML: markdown(m.text) });
  for (const pre of node.querySelectorAll("pre")) {
    const text = pre.textContent;
    const copy = el("button", { type: "button", className: "copy", textContent: "Copy" });
    copy.onclick = async () => {
      try { await navigator.clipboard.writeText(text); copy.textContent = "Copied"; }
      catch { copy.textContent = "Couldn't copy"; }
      setTimeout(() => { copy.textContent = "Copy"; }, 1500);
    };
    pre.before(copy);
  }
  return node;
}
function drawChat() {
  $("chat").replaceChildren(...(current.chat.length ? current.chat.map(bubble)
    : [el("p", { className: "muted", textContent: helper.problem ? helper.problem.replaceAll("`", "") : current.interview ? "Ask for code, explanations or a review. The assistant sees the exercise, your code and your latest test results." : current.webapp ? `${helper.name} can see this step, both of your files, your latest checks and the log.` : `${helper.name} can see this problem, your code and your latest test results.` })]));
  $("chat").scrollTop = $("chat").scrollHeight;
}

function drawUsage(usage) {
  const names = { five_hour: "5-hour limit", seven_day: "Weekly limit" };
  $("usage").textContent = Object.entries(names).filter(([k]) => usage[k] && usage[k].used != null)
    .map(([k, label]) => `${label}: ${Math.round(usage[k].used * 100)}% used`).join(" · ");
}

async function ask(text) {
  text = text.trim();
  if (!text || !current || chatRequest) return;
  const here = current, request = chatRequest = new AbortController();
  here.chat.push({ role: "user", text });
  drawChat();
  drawQuick();
  $("send").textContent = "Stop";
  const live = el("div", { className: "msg md" }, el("p", { className: "muted", textContent: "Thinking…" }));
  const chat = $("chat");
  chat.append(live);
  chat.scrollTop = chat.scrollHeight;
  let answer = "", problem = "", finished = false;
  try {
    const res = await fetch(base(here) + "/chat", {
      method: "POST", headers: { "Content-Type": "application/json" }, signal: request.signal,
      body: JSON.stringify({ id: here.problem.id, mode: $("mode").value, model: $("model").value, messages: here.chat,
        ...typed(here), results: here.webapp ? webResultsForTutor(here) : resultsForTutor(here.results) }),
    });
    if (!res.ok) throw new Error((await res.json()).error);
    const reader = res.body.pipeThrough(new TextDecoderStream()).getReader();
    let buffer = "";
    for (;;) {
      const { value, done } = await reader.read();
      if (done) break;
      buffer += value;
      const lines = buffer.split("\n");
      buffer = lines.pop();
      for (const line of lines) {
        const event = JSON.parse(line);
        if (event.usage) drawUsage(event.usage);
        if (event.error) problem = event.error;
        if (event.done) finished = true;
        if (event.text) {
          const follow = chat.scrollHeight - chat.scrollTop - chat.clientHeight < 40;
          answer += event.text;
          live.innerHTML = markdown(answer);
          if (follow) chat.scrollTop = chat.scrollHeight;
        }
      }
    }
    if (!finished && !problem) problem = "The answer was cut off.";
  } catch (err) {
    if (err.name !== "AbortError") problem = err instanceof TypeError ? "Can't reach the app. Is the window it was started from still open?" : err.message;
  }
  chatRequest = null;
  if (answer) here.chat.push({ role: "assistant", text: answer });
  else here.chat.pop(); // Keep unanswered questions out of the history.
  if (!here.interview || here.session) save(here, { chat: here.chat });
  $("send").textContent = "Send";
  drawQuick();
  if (current === here) {
    drawChat();
    if (!answer && !$("message").value) $("message").value = text;
    if (problem) { chat.append(el("div", { className: "msg error", textContent: problem })); chat.scrollTop = chat.scrollHeight; }
  }
}

$("ask").onsubmit = (e) => {
  e.preventDefault();
  if (chatRequest) return chatRequest.abort();
  const text = $("message").value;
  $("message").value = "";
  ask(text);
};
$("message").onkeydown = (e) => {
  if (e.key === "Enter" && !e.shiftKey && !e.isComposing) { e.preventDefault(); if (!chatRequest) $("ask").requestSubmit(); }
};
$("clear").onclick = () => {
  if (chatRequest || !current.chat.length || !confirm("Clear this chat?")) return;
  current.chat = [];
  drawChat();
  save(current, { chat: [] });
};

/* ---------- Add a problem ---------- */
$("open-import").onclick = () => { $("import-status").textContent = ""; $("import").showModal(); };
$("import-cancel").onclick = () => $("import").close();
$("import-form").onsubmit = async (e) => {
  e.preventDefault();
  $("import-go").disabled = true;
  $("import-status").textContent = `${helper.name} is writing and checking the tests…`;
  try {
    const { id } = await api("/api/import", { text: $("import-text").value, model: $("model").value });
    $("import-text").value = "";
    $("import").close();
    location.hash = `#/p/${id}`;
  } catch (err) { $("import-status").textContent = err.message; }
  $("import-go").disabled = false;
};

/* ---------- Routing ---------- */
function show(view) {
  for (const id of ["home", "interviews", "webapps", "work"]) $(id).hidden = id !== view;
}
function setWorkspace(kind) {
  const interview = kind === "interview", webapp = kind === "webapp";
  if (editor.getDoc() !== mainDoc) editor.swapDoc(mainDoc);
  $("work").classList.toggle("webapp", webapp);
  $("file-tabs").hidden = $("pane-tabs").hidden = !webapp;
  $("preview").replaceChildren(); // Unload the last app.
  $("preview").hidden = $("log").hidden = true;
  $("results").hidden = $("submit").hidden = false;
  $("complexity").hidden = kind !== "problem";
  $("run").textContent = webapp ? "Run app" : "Run examples";
  $("reset").textContent = webapp ? "Reset file" : "Reset code";
  for (const id of ["mode", "clear"]) $(id).hidden = interview;
  $("assistant-title").hidden = !interview;
  $("submit").textContent = interview ? "Submit phase" : webapp ? "Check step" : "Submit";
  $("message").placeholder = interview ? "Ask the AI assistant" : webapp ? "Ask about this app" : "Ask about this problem";
  if (!interview) {
    for (const id of ["coding", "tutor", "ask"]) $(id).hidden = false;
    $("work").classList.remove("solo", "no-ai");
    editor.setOption("readOnly", false);
    $("run").disabled = $("submit").disabled = false;
    stopTimer();
  }
}
async function route() {
  if (saveTimer) await saveCode();
  chatRequest?.abort();
  const hash = location.hash, match = hash.match(/^#\/p\/([\w-]+)$/), interview = hash.match(/^#\/i\/([\w-]+)$/), webapp = hash.match(/^#\/w\/([\w-]+)$/);
  const inInterviews = interview || hash === "#/interviews";
  const inWebapps = webapp || hash === "#/webapps";
  $("nav-problems").ariaCurrent = inInterviews || inWebapps ? null : "page";
  $("nav-webapps").ariaCurrent = inWebapps ? "page" : null;
  $("nav-interviews").ariaCurrent = inInterviews ? "page" : null;
  stopTimer();
  stopLog();
  if (current?.webapp) api("/api/webapp/stop", { id: current.problem.id }).catch(() => {});
  try {
    if (webapp) {
      const data = await api("/api/webapp/" + webapp[1]);
      if (location.hash === hash) openWebapp(data);
    } else if (hash === "#/webapps") {
      const data = await api("/api/webapps");
      if (location.hash !== hash) return;
      current = null;
      drawWebapps(data);
    } else if (interview) {
      const data = await api("/api/interview/" + interview[1]);
      if (location.hash === hash) openInterview(data);
    } else if (hash === "#/interviews") {
      const data = await api("/api/interviews");
      if (location.hash !== hash) return;
      current = null;
      drawInterviews(data.interviews);
    } else if (match) {
      const data = await api("/api/problem/" + match[1]);
      if (location.hash !== hash) return;
      current = { ...data, results: null };
      document.title = data.problem.title;
      show("work");
      setWorkspace("problem");
      drawStatement(data.problem);
      setCode(data.code ?? data.problem.starter);
      editor.refresh();
      $("saved").textContent = "";
      $("results").replaceChildren(el("p", { className: "muted", textContent: "Run the examples with Ctrl+Enter. Submit with Ctrl+Shift+Enter to check every test." }));
      drawChat();
      drawQuick();
    } else {
      catalog = await api("/api/problems");
      if (location.hash !== hash) return;
      current = null;
      document.title = "Interview practice";
      show("home");
      drawHome();
    }
  } catch (err) {
    current = null;
    show("home");
    $("topics").replaceChildren(el("p", { className: "fail", textContent: err.message }));
  }
}
addEventListener("hashchange", route);
addEventListener("beforeunload", (e) => { if (saveTimer) { saveCode(); e.preventDefault(); } });
addEventListener("DOMContentLoaded", async () => {
  try { await loadHelper(); } catch { /* route() shows the reason. */ }
  route();
}); // The other scripts load after this file.
