// Runs inside a learner's page during a check. fetch() is replaced, so no server or internet is needed.
// The runner wraps this file and one check in a function, so nothing here clashes with the page's own names.
const calls = [], routes = [], pageErrors = [];

const mock = (method, path, answer) => routes.unshift({ method, path, answer });
const wait = (ms) => new Promise((done) => setTimeout(done, ms));
const need = (ok, message) => { if (!ok) throw new Error(message); };
const find = (selector) => {
  const node = document.querySelector(selector);
  need(node, `The page has no element matching ${selector}.`);
  return node;
};
const text = (selector) => find(selector).textContent.trim();
const click = (selector) => find(selector).click();
const submit = (selector) => find(selector).requestSubmit();
const type = (selector, value) => {
  const node = find(selector);
  node.value = value;
  for (const name of ["input", "change"]) node.dispatchEvent(new Event(name, { bubbles: true }));
};
const until = async (test, message) => {
  const end = Date.now() + 3000;
  while (!test()) {
    if (Date.now() > end) throw new Error(typeof message === "function" ? message() : message);
    await wait(25);
  }
};

window.fetch = async (input, options = {}) => {
  const request = input instanceof Request ? input : null;
  const url = new URL(request ? request.url : input, location.href);
  const method = (options.method || request?.method || "GET").toUpperCase();
  const headers = new Headers(options.headers || request?.headers);
  const raw = options.body ?? (request && method !== "GET" ? await request.text() : undefined);
  let body = raw;
  try { body = JSON.parse(raw); } catch { /* Not JSON: keep the text. */ }
  const call = { method, path: url.pathname, query: Object.fromEntries(url.searchParams), type: headers.get("Content-Type") || "", body };
  calls.push(call);
  const route = url.origin === location.origin && routes.find((r) => r.method === method && r.path === call.path);
  if (!route) {
    pageErrors.push(`It called ${method} ${url.origin === location.origin ? call.path : url.href}, which this check didn't expect.`);
    return new Response('{"error": "Not found"}', { status: 404, headers: { "Content-Type": "application/json" } });
  }
  const answer = route.answer(call);
  await wait(answer.delay || 10);
  if (answer === "offline") throw new TypeError("Failed to fetch");
  const status = answer.status || 200;
  return new Response(status === 204 ? null : JSON.stringify(answer.json), { status, headers: { "Content-Type": "application/json" } });
};
addEventListener("error", (e) => pageErrors.push(e.lineno ? `${e.message} (page.html, line ${e.lineno})` : e.message));
addEventListener("unhandledrejection", (e) => pageErrors.push(`Uncaught in a promise: ${e.reason?.message || e.reason}`));

function runCheck(index, prepare, run) {
  prepare();
  const report = (error) => parent.postMessage({ check: index, ok: !error, error }, "*");
  addEventListener("DOMContentLoaded", () => setTimeout(async () => {
    try { await run(); report(null); }
    catch (err) { report([err.message, ...new Set(pageErrors)].join("\n")); }
  }));
}
