'use strict';
/* Web app projects. Shares the workspace (editor, results, chat) with app.js. */

/* ---------- Colors for page.html: HTML with JavaScript and CSS inside ---------- */
CodeMirror.defineMode("webpage", () => {
  const words = /^(?:async|await|break|case|catch|class|const|continue|default|delete|do|else|export|extends|finally|for|from|function|if|import|in|instanceof|let|new|null|of|return|static|super|switch|this|throw|true|false|try|typeof|undefined|var|void|while|yield)$/;
  const until = (stream, state, end, style) => {
    while (!stream.eol()) {
      if (stream.match(end)) { state.block = null; return style; }
      if (stream.next() === "\\" && end === "`") stream.next();
    }
    return style;
  };
  return {
    startState: () => ({ where: "html", block: null, next: "html" }),
    lineComment: "//",
    token(stream, state) {
      if (state.block) return until(stream, state, state.block, state.block === "`" ? "string" : "comment");
      if (stream.eatSpace()) return null;
      if (state.where === "html") {
        if (stream.match("<!--")) { state.block = "-->"; return "comment"; }
        const tag = stream.match(/^<\/?([\w!-]+)/);
        if (tag) { state.where = "tag"; state.next = tag[0] === "<script" ? "js" : tag[0] === "<style" ? "css" : "html"; return "keyword"; }
        stream.next();
        stream.eatWhile(/[^<]/);
        return null;
      }
      if (state.where === "tag") {
        if (stream.match(/^\/?>/)) { state.where = state.next; return "keyword"; }
        if (stream.match(/^"[^"]*"?|^'[^']*'?/)) return "string";
        if (stream.match(/^[\w-]+/)) return "def";
        stream.next();
        return null;
      }
      const tag = stream.match(/^<\/(?:script|style)/);
      if (tag) { state.where = "tag"; state.next = "html"; return "keyword"; }
      if (stream.match("/*")) { state.block = "*/"; return "comment"; }
      if (state.where === "js") {
        if (stream.match("//")) { stream.skipToEnd(); return "comment"; }
        if (stream.match("`")) { state.block = "`"; return "string"; }
      }
      if (stream.match(/^"(?:[^"\\]|\\.)*"?|^'(?:[^'\\]|\\.)*'?/)) return "string";
      if (stream.match(/^#?\d[\w.%]*/)) return "number";
      const word = stream.match(/^[\w$-]+/.test(stream.string.slice(stream.pos)) && state.where === "css" ? /^[\w-]+/ : /^[\w$]+/);
      if (word) return state.where === "js" && words.test(word[0]) ? "keyword" : null;
      stream.next();
      return null;
    },
  };
});

/* ---------- List ---------- */
function drawWebapps({ projects, apis }) {
  document.title = "Web apps";
  show("webapps");
  $("project-list").replaceChildren(...projects.map((p) => {
    const done = p.steps && p.passed >= p.steps;
    const progress = !p.steps ? (p.started ? "In progress" : "No steps") : done ? "Finished" : `${p.passed} of ${p.steps} steps`;
    const card = el("a", { className: "card project", href: `#/w/${p.id}` }, el("h2", { textContent: p.title }),
      el("p", { textContent: p.about.replace(/\*\*/g, "") }),
      el("div", { className: "tags" }, el("span", { className: p.difficulty, textContent: p.difficulty }), ` · Uses ${p.uses.join(", ")} · `, el("span", { className: done ? "pass" : "", textContent: progress })));
    if (p.steps) card.append(el("progress", { value: p.passed, max: p.steps, ariaLabel: `${p.title}: steps finished` }));
    return card;
  }));
  $("api-list").replaceChildren(...apis.map(apiRow));
}

function apiRow(a) {
  const url = el("input", { value: a.url, ariaLabel: `${a.name} address`, spellcheck: false });
  const status = el("p", { className: "muted", role: "status" }), output = el("pre", { hidden: true });
  const send = button("Send", null, "primary");
  const form = el("form", { className: "try" }, el("span", { className: "tags", textContent: "GET" }), url, send);
  send.type = "submit";
  form.onsubmit = async (e) => {
    e.preventDefault();
    send.disabled = true;
    status.className = "muted";
    status.textContent = "Waiting for an answer…";
    try {
      const r = await api("/api/webapps/try", { url: url.value });
      status.className = r.status < 400 ? "pass" : "fail";
      status.textContent = `Status ${r.status} · ${r.ms} ms · ${r.size.toLocaleString()} bytes`;
      output.hidden = false;
      output.textContent = r.text;
    } catch (err) { status.className = "fail"; status.textContent = err.message; }
    send.disabled = false;
  };
  return el("details", { className: "card" }, el("summary", {}, el("strong", { textContent: a.name }), el("span", { className: "muted", textContent: a.about })),
    el("p", {}, el("span", { innerHTML: inline(a.note) }), " ", el("a", { href: a.docs, target: "_blank", rel: "noreferrer", textContent: "Documentation" })),
    el("p", { textContent: `Idea: ${a.idea}.` }), form, status, output);
}

/* ---------- Workspace ---------- */
const FILES = { app: "app.py", page: "page.html" };
const webFiles = (item) => ({ app: item.docs.app.getValue(), page: item.docs.page.getValue() });
let logTimer = null;

function openWebapp(data) {
  current = { webapp: true, ...data, results: null, log: [], logNext: 0,
    docs: { app: CodeMirror.Doc(data.files.app, "python"), page: CodeMirror.Doc(data.files.page, "webpage") } };
  document.title = data.problem.title;
  show("work");
  setWorkspace("webapp");
  drawSteps();
  const step = data.problem.steps[data.passed];
  openFile(step && /page\.html/.test(step.text) ? "page" : "app");
  $("saved").textContent = "";
  $("preview").replaceChildren(el("p", { className: "muted", textContent: "Press Run app to see your app here." }));
  drawLog();
  openPane("results");
  $("results").replaceChildren(el("p", { className: "muted", textContent: data.problem.steps.length
    ? "Run your app with Ctrl+Enter. Check the step with Ctrl+Shift+Enter." : "Run your app with Ctrl+Enter." }));
  $("submit").hidden = !data.problem.steps.length;
  drawChat();
  drawQuick();
}

function openFile(name) {
  current.file = name;
  editor.swapDoc(current.docs[name]);
  editor.refresh();
  for (const key of Object.keys(FILES)) $("file-" + key).ariaPressed = key === name;
}
for (const key of Object.keys(FILES)) $("file-" + key).onclick = () => { openFile(key); editor.focus(); };

const PANES = { results: "Checks", preview: "App", log: "Log" };
function openPane(name) {
  for (const key of Object.keys(PANES)) { $(key).hidden = key !== name; $("pane-" + key).ariaPressed = key === name; }
}
for (const key of Object.keys(PANES)) $("pane-" + key).onclick = () => openPane(key);

function drawSteps() {
  const p = current.problem, box = [el("h1", { textContent: p.title }),
    el("p", { className: "meta" }, el("span", { className: p.difficulty, textContent: p.difficulty }), ` · Uses ${p.uses.join(", ")}`)];
  const intro = el("div", { className: "md", innerHTML: markdown(p.intro) });
  if (p.steps.length && current.passed >= p.steps.length) {
    box.push(el("div", { className: "question" }, el("h2", { textContent: "Project finished" }),
      el("p", { textContent: "Every check passes. Explaining it out loud is the other half of a craft demo." }),
      button("Practice the interview", () => { $("mode").value = "interview"; $("mode").dispatchEvent(new Event("change")); ask("Interview me about this app."); }, "primary")));
  }
  box.push(intro);
  p.steps.forEach((s, i) => {
    const title = `Step ${i + 1}: ${s.title}`;
    if (i === current.passed) box.push(el("section", { className: "phase" }, el("h2", { textContent: title }), el("div", { className: "md", innerHTML: markdown(s.text) })));
    else if (i < current.passed) box.push(el("details", { className: "phase" }, el("summary", {}, el("span", { className: "pass", textContent: "✓ " }), title), el("div", { className: "md", innerHTML: markdown(s.text) })));
    else box.push(el("p", { className: "phase muted", textContent: title }));
  });
  $("statement").replaceChildren(...box);
  $("statement").querySelector("section.phase")?.scrollIntoView({ block: "nearest" });
  if (current.passed === 0) $("statement").scrollTop = 0;
}

/* ---------- Running the app ---------- */
// The other name for this computer, so the browser keeps a stuck page from freezing this one.
const appHost = location.hostname === "localhost" ? "127.0.0.1" : "localhost";

async function runApp() {
  const here = current;
  $("run").disabled = $("submit").disabled = true;
  openPane("preview");
  $("preview").replaceChildren(el("p", { className: "muted", textContent: "Starting…" }));
  try {
    clearTimeout(saveTimer);
    saveTimer = null;
    const r = await api("/api/webapp/run", { id: here.problem.id, files: webFiles(here) });
    if (current !== here) return;
    $("saved").textContent = "Saved";
    here.log = [];
    here.logNext = 0;
    drawLog();
    if (r.fatal) {
      here.summary = "app.py didn't load:\n" + r.fatal;
      return $("preview").replaceChildren(el("p", { className: "verdict fail", textContent: "app.py didn't load" }), el("pre", { textContent: r.fatal }));
    }
    const address = el("input", { value: "/", ariaLabel: "Path in your app", spellcheck: false });
    const root = `http://${appHost}:${r.port}`;
    const frame = el("iframe", { src: root + "/", title: "Your app" });
    const tab = el("a", { href: root + "/", target: "_blank", rel: "noreferrer", textContent: "Open in new tab" });
    const go = () => { const p = address.value.startsWith("/") ? address.value : "/" + address.value; frame.src = tab.href = root + p; };
    const form = el("form", { className: "address" }, address, el("button", { textContent: "Go" }), tab);
    form.onsubmit = (e) => { e.preventDefault(); go(); };
    $("preview").replaceChildren(form, frame);
    pollLog(here);
  } catch (err) {
    if (current === here) $("preview").replaceChildren(el("p", { className: "fail", textContent: err.message }));
  } finally { $("run").disabled = $("submit").disabled = false; }
}

function stopLog() { clearTimeout(logTimer); logTimer = null; }
async function pollLog(here) {
  stopLog();
  let alive = true;
  try {
    const r = await api("/api/webapp/log", { id: here.problem.id, after: here.logNext });
    if (current !== here) return;
    alive = r.alive;
    here.logNext = r.next;
    if (r.events.length) {
      here.log = here.log.concat(r.events).slice(-300);
      drawLog();
    }
  } catch { /* The app window may have closed; the next action will say so. */ }
  if (current === here && alive) logTimer = setTimeout(() => pollLog(here), 800);
}
function drawLog() {
  const box = $("log"), errors = current.log.filter((e) => e.kind === "error").length;
  $("pane-log").textContent = errors ? `Log (${errors} ${errors === 1 ? "error" : "errors"})` : "Log";
  $("pane-log").classList.toggle("fail", !!errors);
  box.replaceChildren(...(current.log.length ? current.log.map((e) => el("div", { className: e.kind === "error" || e.status >= 500 ? "line fail" : "line",
    textContent: e.kind === "request" ? `${e.log}  →  ${e.status}  (${e.ms} ms)` : e.log }))
    : [el("p", { className: "muted", textContent: "Requests, errors and anything you print() in app.py show up here." })]));
  box.scrollTop = box.scrollHeight;
}

/* ---------- Checking a step ---------- */
function pageCheck(port, index) {
  return new Promise((done) => {
    const frame = el("iframe", { className: "checking", src: `http://${appHost}:${port}/__check?n=${index}`, title: "Checking your page", tabIndex: -1 });
    const finish = (result) => { clearTimeout(limit); removeEventListener("message", hear); frame.remove(); done(result); };
    const hear = (e) => { if (e.source === frame.contentWindow && e.data?.check === index) finish({ ok: e.data.ok === true, error: String(e.data.error || "") }); };
    const limit = setTimeout(() => finish({ ok: false, error: "The page didn't finish within 8 s. Is there an endless loop?" }), 8000);
    addEventListener("message", hear);
    document.body.append(frame);
  });
}

async function checkStep() {
  const here = current;
  $("run").disabled = $("submit").disabled = true;
  openPane("results");
  $("results").replaceChildren(el("p", { className: "muted", textContent: "Checking…" }));
  try {
    clearTimeout(saveTimer);
    saveTimer = null;
    const r = await api("/api/webapp/check", { id: here.problem.id, files: webFiles(here) });
    const results = r.results;
    if (r.page) {
      const outcomes = await Promise.all(r.page.checks.map((_, i) => pageCheck(r.page.port, i)));
      r.page.checks.forEach((c, i) => results.push({ ...c, ...outcomes[i] }));
    }
    const ok = results.every((x) => x.ok), wasDone = here.passed >= here.problem.steps.length;
    results.sort((a, b) => (b.step === r.step) - (a.step === r.step));
    here.summary = `Checks for step ${r.step + 1}: ${results.filter((x) => x.ok).length} of ${results.length} passed.\n`
      + results.filter((x) => !x.ok).slice(0, 4).map((x) => `FAILED: ${x.title}\n${x.error}`).join("\n");
    if (ok && !wasDone) Object.assign(here, await api("/api/webapp/passed", { id: here.problem.id, step: r.step }), { chat: here.chat });
    if (current !== here) return;
    $("saved").textContent = "Saved";
    drawChecks(results, r.step, ok);
    if (ok && !wasDone) drawSteps();
  } catch (err) {
    if (current === here) $("results").replaceChildren(el("p", { className: "fail", textContent: err.message }));
  } finally { $("run").disabled = $("submit").disabled = false; }
}

function drawChecks(results, step, ok) {
  const last = step === current.problem.steps.length - 1;
  const box = $("results");
  box.replaceChildren(el("p", { className: "verdict " + (ok ? "pass" : "fail"), textContent: ok
    ? (last ? "Every step passes. Project finished" : `Step ${step + 1} passed. Step ${step + 2} is open`)
    : `${results.filter((r) => r.ok).length} of ${results.length} checks passed` }));
  let opened = false;
  for (const r of results) {
    const line = [el("span", { className: r.ok ? "pass" : "fail", textContent: r.ok ? "Passed" : "Failed" }), ` · ${r.title}`,
      r.step === step ? "" : el("span", { className: "muted", textContent: ` (step ${r.step + 1})` })];
    if (r.ok && !r.stdout) { box.append(el("div", { className: "check" }, ...line)); continue; }
    box.append(el("details", { open: !r.ok && !opened }, el("summary", {}, ...line),
      ...(r.error ? [el("pre", { textContent: r.error })] : []), ...(r.stdout ? [el("p", { className: "muted", textContent: "Printed:" }), el("pre", { textContent: r.stdout })] : [])));
    if (!r.ok) opened = true;
  }
  box.scrollTop = 0;
}

function webResultsForTutor(here) {
  const lines = here.log.slice(-15).map((e) => e.kind === "request" ? `${e.log} -> ${e.status}` : e.log);
  return (here.summary || "Not checked yet.") + (lines.length ? "\n\nRecent log from the running app:\n" + lines.join("\n") : "");
}
