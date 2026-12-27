"""The web app projects and the list of free APIs. Contains the reference solutions (spoilers!).

Each step has `api` checks (Python, run against app.py) and `page` checks (JavaScript, run inside page.html).
All checks fake the outside APIs, so they work offline and don't use up anyone's limits.
`app` and `page` on a step are the reference solution at that point; None means unchanged from the step before.
"""

FREE_APIS = [
    dict(name="Open-Meteo", about="Weather forecasts for any place", url="https://api.open-meteo.com/v1/forecast?latitude=48.85&longitude=2.35&current=temperature_2m,wind_speed_10m",
         docs="https://open-meteo.com/en/docs", idea="A packing list that depends on the forecast", note="Free for non-commercial use."),
    dict(name="Open-Meteo Geocoding", about="Turns a place name into coordinates", url="https://geocoding-api.open-meteo.com/v1/search?name=Paris&count=3",
         docs="https://open-meteo.com/en/docs/geocoding-api", idea="Search-as-you-type for cities", note="A name it can't find gives a 200 with no `results` key."),
    dict(name="Frankfurter", about="Exchange rates from central banks", url="https://api.frankfurter.dev/v1/latest?base=USD&symbols=EUR,GBP",
         docs="https://frankfurter.dev", idea="A travel expense splitter in several currencies", note="Rates change once per working day, so cache them."),
    dict(name="Open Library", about="Books, authors and covers", url="https://openlibrary.org/search.json?q=dune&limit=3&fields=key,title,author_name,first_publish_year",
         docs="https://openlibrary.org/developers/api", idea="A reading list with search", note="Can take a few seconds. Ask only for the `fields` you need."),
    dict(name="GitHub", about="Public repositories, users and issues", url="https://api.github.com/repos/python/cpython",
         docs="https://docs.github.com/en/rest", idea="A dashboard comparing repositories", note="Without a login, the limit is 60 requests an hour. Good for practicing rate limits."),
    dict(name="Hacker News", about="Stories and comments", url="https://hacker-news.firebaseio.com/v0/item/8863.json",
         docs="https://github.com/HackerNews/API", idea="A news reader with paging", note="Lists return only ids, so you fetch each story separately. Good for practicing parallel calls."),
    dict(name="Nager.Date", about="Public holidays by country and year", url="https://date.nager.at/api/v3/PublicHolidays/2027/US",
         docs="https://date.nager.at/Api", idea="A working-days calculator for payroll", note="Results for a past year never change."),
    dict(name="Wikipedia", about="Short summaries of articles", url="https://en.wikipedia.org/api/rest_v1/page/summary/Intuit",
         docs="https://en.wikipedia.org/api/rest_v1/", idea="Hover cards that explain a term", note="Put the title in the path with spaces as underscores."),
    dict(name="TVmaze", about="TV shows and episodes", url="https://api.tvmaze.com/search/shows?q=office",
         docs="https://www.tvmaze.com/api", idea="A tracker for the shows you watch", note="Summaries contain HTML, so don't put them in a page unchecked."),
    dict(name="PokéAPI", about="Pokémon data", url="https://pokeapi.co/api/v2/pokemon?limit=5",
         docs="https://pokeapi.co/docs/v2", idea="A searchable list with a detail page", note="Lists have `next` and `previous` links. Good for practicing paging."),
    dict(name="TheMealDB", about="Recipes", url="https://www.themealdb.com/api/json/v1/1/search.php?s=pasta",
         docs="https://www.themealdb.com/api.php", idea="A meal planner with a shopping list", note="The `1` in the address is a shared test key for learning. No results comes back as `null`."),
    dict(name="DummyJSON", about="Made-up shop data", url="https://dummyjson.com/products?limit=2",
         docs="https://dummyjson.com/docs", idea="A shop front with a basket", note="Accepts POST, PUT and DELETE too, but doesn't really save anything."),
]

STYLE = """<style>
  body { font: 16px/1.5 system-ui, sans-serif; max-width: 560px; margin: 32px auto; padding: 0 16px; }
  input, select, button { font: inherit; padding: 6px 10px; }
  .error { color: #b3261e; }
</style>"""

PROJECTS = []


def step(title, text, api=(), page=(), app=None, html=None):
    return dict(title=title, text=text, api=[dict(title=t, code=c) for t, c in api],
                page=[dict(title=t, mock=m, run=r) for t, m, r in page], app=app, html=html)


def project(id, title, difficulty, uses, intro, app, page, steps, setup=""):
    PROJECTS.append(dict(id=id, title=title, difficulty=difficulty, uses=uses, intro=intro, app=app, page=page, steps=steps, setup=setup))


# ================================================================== 1. weather
WEATHER_PAGE = """<!DOCTYPE html>
<title>Weather</title>
%s
<h1>Weather</h1>
<form id="search">
  <input id="city" placeholder="City" aria-label="City">
  <button id="go">Show weather</button>
</form>
<p id="result" role="status"></p>

<script>
const form = document.querySelector("#search");
const city = document.querySelector("#city");
const go = document.querySelector("#go");
const result = document.querySelector("#result");

form.addEventListener("submit", async (event) => {
  event.preventDefault();  // stop the browser from reloading the page
%s
});
</script>
"""

WEATHER_1 = """from flask import Flask, request
import requests

app = Flask(__name__)


@app.get("/api/health")
def health():
    return {"status": "ok"}
"""

WEATHER_2 = WEATHER_1 + """

@app.get("/api/weather")
def weather():
    city = request.args.get("city", "").strip()
    found = requests.get("https://geocoding-api.open-meteo.com/v1/search",
                         params={"name": city, "count": 1}).json()
    place = found["results"][0]
    forecast = requests.get("https://api.open-meteo.com/v1/forecast", params={
        "latitude": place["latitude"], "longitude": place["longitude"],
        "current": "temperature_2m,wind_speed_10m"}).json()
    now = forecast["current"]
    return {"city": place["name"], "country": place["country_code"],
            "temperature": now["temperature_2m"], "wind": now["wind_speed_10m"]}
"""

WEATHER_3 = WEATHER_2.replace("""    found = requests""", """    if not city:
        return {"error": "Enter a city."}, 400
    found = requests""").replace("""    place = found["results"][0]
""", """    if not found.get("results"):
        return {"error": f"No place called {city}."}, 404
    place = found["results"][0]
""")

WEATHER_4 = WEATHER_1 + """

def fetch(url, params):
    response = requests.get(url, params=params, timeout=5)
    response.raise_for_status()
    return response.json()


@app.get("/api/weather")
def weather():
    city = request.args.get("city", "").strip()
    if not city:
        return {"error": "Enter a city."}, 400
    try:
        found = fetch("https://geocoding-api.open-meteo.com/v1/search", {"name": city, "count": 1})
        if not found.get("results"):
            return {"error": f"No place called {city}."}, 404
        place = found["results"][0]
        now = fetch("https://api.open-meteo.com/v1/forecast", {
            "latitude": place["latitude"], "longitude": place["longitude"],
            "current": "temperature_2m,wind_speed_10m"})["current"]
    except requests.RequestException:
        return {"error": "The weather service isn't answering. Try again soon."}, 502
    return {"city": place["name"], "country": place["country_code"],
            "temperature": now["temperature_2m"], "wind": now["wind_speed_10m"]}
"""

WEATHER_SETUP = """
PARIS = {"results": [{"name": "Paris", "country_code": "FR", "latitude": 48.85, "longitude": 2.35}]}
def good(net):
    net.reply("geocoding-api.open-meteo.com", PARIS)
    net.reply("//api.open-meteo.com", {"current": {"temperature_2m": 10.4, "wind_speed_10m": 9.1}})
"""

WEATHER_MOCK = 'mock("GET", "/api/weather", () => ({ json: { city: "Paris", country: "FR", temperature: 10.4, wind: 9.1 } }));'

project("weather", "Weather lookup", "Easy", ["Open-Meteo"],
        "Type a city, see its weather. Your Python API sits between the page and two outside APIs, which is the shape of most integration work.\n\nThe page never calls Open-Meteo itself. It asks your API, and your API does the work.",
        'from flask import Flask, request\nimport requests\n\napp = Flask(__name__)\n\n\n# Your routes go here.\n',
        WEATHER_PAGE % (STYLE, "  // Your code goes here."),
        [
            step("Your first endpoint", """An **endpoint** is an address your server answers. In Flask you write a function and put its method and path above it:

```python
@app.get("/api/hello")
def hello():
    return {"message": "hi"}
```

Returning a dict sends JSON with status `200`.

**Do this:** add `GET /api/health` that returns `{"status": "ok"}`. Real services have one so other systems can tell they're running.

Press **Run app**, then open `/api/health` in the new tab to see it.""",
                 [("GET /api/health returns the status", 'body = call("GET", "/api/health").data()\nneed(body == {"status": "ok"}, f"Expected {{\'status\': \'ok\'}}, got {body}")')],
                 app=WEATHER_1),
            step("Call an outside API", """Add `GET /api/weather?city=Paris`. It takes two calls, because the forecast needs coordinates:

1. `https://geocoding-api.open-meteo.com/v1/search` with `name` and `count=1`. The place is in `results[0]`: use its `name`, `country_code`, `latitude` and `longitude`.
2. `https://api.open-meteo.com/v1/forecast` with `latitude`, `longitude` and `current=temperature_2m,wind_speed_10m`. The numbers are under `current`.

Return only what the page needs:

```
{"city": "Paris", "country": "FR", "temperature": 10.4, "wind": 9.1}
```

Read the query with `request.args.get("city")`, and call out with `requests.get(url, params={...}).json()`. Use `params` rather than building the address yourself, so names like `São Paulo` are encoded correctly.

Try both addresses under **Free APIs** first. Always look at a real response before you write code for it.""",
                 [("Returns the city's weather", 'good(net)\nbody = call("GET", "/api/weather?city=Paris").data()\nneed(body == {"city": "Paris", "country": "FR", "temperature": 10.4, "wind": 9.1}, f"Got {body}")'),
                  ("Asks for the forecast at the right place", 'good(net)\ncall("GET", "/api/weather?city=Paris").expect(200)\nq = [c["query"] for c in net.calls if "/forecast" in c["url"]]\nneed(q and (q[0].get("latitude"), q[0].get("longitude")) == ("48.85", "2.35"), f"The forecast call should use the coordinates from the first call. It sent {q}")'),
                  ("Handles spaces and accents in names", 'good(net)\ncall("GET", "/api/weather?city=S%C3%A3o%20Paulo").expect(200)\nneed(net.calls[0]["query"].get("name") == "São Paulo", f"The API was asked for {net.calls[0][\'query\'].get(\'name\')!r} instead of \'São Paulo\'")')],
                 app=WEATHER_2),
            step("Say what went wrong", """Right now a missing or misspelled city crashes your code, and the caller sees a `500`. That status means "the server is broken", which isn't true here.

- City missing or blank: status **`400`**, because the request is wrong. Don't call the outside API.
- City not found: status **`404`**. Open-Meteo answers `200` with no `results` key at all, so `found["results"]` raises a `KeyError`.

Send errors as `{"error": "a message a person can read"}`. In Flask, return the status second:

```python
return {"error": "Enter a city."}, 400
```

Using one shape for every error lets the page handle them all the same way.""",
                 [("Missing city gives 400", 'good(net)\ncall("GET", "/api/weather").error(400)\nneed(not net.calls, "Check the city before calling the outside API.")'),
                  ("Blank city gives 400", 'good(net)\ncall("GET", "/api/weather?city=%20%20").error(400)'),
                  ("Unknown city gives 404", 'good(net)\nnet.reply("geocoding-api", {"generationtime_ms": 0.03})\ncall("GET", "/api/weather?city=zzqqxx").error(404)')],
                 app=WEATHER_3),
            step("Survive a bad day", """Outside APIs get slow, go down, and return errors. Your app should stay calm.

- **Timeout:** pass `timeout=5` to every `requests.get`. Without it, a stuck API can hang your server forever.
- **Bad status:** `requests` doesn't complain about a `500` by itself. Call `response.raise_for_status()` to turn it into an exception.
- **Catch it:** `requests.RequestException` covers timeouts, lost connections and bad statuses.

When Open-Meteo fails, return status **`502`** ("the service I depend on failed") with an `error` message. Don't show the caller your internal error text.

Both calls need the same treatment, so a small helper function is worth it.""",
                 [("Every call has a timeout", 'good(net)\ncall("GET", "/api/weather?city=Paris").expect(200)\nneed(all(c["timeout"] for c in net.calls), "Pass timeout=5 to every requests.get call.")'),
                  ("A timeout gives 502", 'good(net)\nnet.fail("geocoding-api")\ncall("GET", "/api/weather?city=Paris").error(502)'),
                  ("A lost connection on the second call gives 502", 'good(net)\nnet.fail("/forecast", "connection")\ncall("GET", "/api/weather?city=Paris").error(502)'),
                  ("A 500 from Open-Meteo gives 502", 'good(net)\nnet.reply("/forecast", {"error": True}, 500)\ncall("GET", "/api/weather?city=Paris").error(502)')],
                 app=WEATHER_4),
            step("Connect the page", """Switch to **page.html**. The form is there, but submitting it does nothing yet.

`fetch` calls your API from the page. It takes two waits: one for the response, one for its JSON.

```js
const response = await fetch("/api/weather?city=" + encodeURIComponent(city.value));
const data = await response.json();
```

`encodeURIComponent` does the job `params` did in Python.

**Do this:** when the form is submitted, call your API and put the city, temperature and wind in `#result`, for example `Paris, FR: 10.4 °C, wind 9.1 km/h`.

Set `result.textContent`, not `innerHTML`. With `innerHTML`, text from an API could run as code in your page.""",
                 page=[("Shows the weather after a search", WEATHER_MOCK, 'type("#city", "Paris"); submit("#search");\nawait until(() => text("#result").includes("10.4") && text("#result").includes("Paris"), "#result should show Paris and 10.4. It shows: " + text("#result"));'),
                       ("Encodes the city in the address", WEATHER_MOCK, 'type("#city", "Trinidad & Tobago"); submit("#search");\nawait until(() => calls.length, "Submitting the form should call your API.");\nneed(calls[0].query.city === "Trinidad & Tobago", "Your API was asked for \\"" + calls[0].query.city + "\\" instead of \\"Trinidad & Tobago\\". Use encodeURIComponent.");'),
                       ("Treats API text as text, not HTML", 'mock("GET", "/api/weather", () => ({ json: { city: "<b id=evil>X</b>", country: "FR", temperature: 1, wind: 2 } }));', 'type("#city", "x"); submit("#search");\nawait until(() => text("#result").includes("X"), "#result should show the city.");\nneed(!document.querySelector("#evil"), "The city was treated as HTML. Use textContent instead of innerHTML.");')],
                 html=WEATHER_PAGE % (STYLE, """  const response = await fetch("/api/weather?city=" + encodeURIComponent(city.value));
  const data = await response.json();
  result.textContent = `${data.city}, ${data.country}: ${data.temperature} °C, wind ${data.wind} km/h`;""")),
            step("Loading and error states", """A page that calls an API has four states: waiting to start, **loading**, success and **error**. Interviewers look for the middle ones because people forget them.

- **Loading:** put `Loading…` in `#result` and disable the `#go` button, so nobody sends the request twice.
- **API error:** `fetch` does **not** throw on a `404` or `502`. Check `response.ok`, and show the `error` message your API sent.
- **No connection:** `fetch` does throw here, so catch it and show a message.
- **Always** turn the button back on. `finally` is made for this.

```js
try {
  // fetch, check response.ok, show the result
} catch (err) {
  // show a message
} finally {
  go.disabled = false;
}
```

When this passes, you've built a complete small integration. Ask the tutor to interview you about it.""",
                 page=[("Shows loading and disables the button", 'mock("GET", "/api/weather", () => ({ delay: 400, json: { city: "Paris", country: "FR", temperature: 10.4, wind: 9.1 } }));', 'type("#city", "Paris"); submit("#search");\nawait until(() => /loading/i.test(text("#result")), "#result should say Loading… while waiting.");\nneed(find("#go").disabled, "Disable #go while waiting.");\nawait until(() => text("#result").includes("10.4"), "#result should show the weather afterwards.");\nawait until(() => !find("#go").disabled, "Turn #go back on afterwards.");'),
                       ("Shows your API's error message", 'mock("GET", "/api/weather", () => ({ status: 404, json: { error: "No place called Zzz." } }));', 'type("#city", "Zzz"); submit("#search");\nawait until(() => text("#result").includes("No place called Zzz."), "#result should show the error from your API. It shows: " + text("#result"));\nawait until(() => !find("#go").disabled, "Turn #go back on after an error.");'),
                       ("Copes with no connection", 'mock("GET", "/api/weather", () => "offline");', 'type("#city", "Paris"); submit("#search");\nawait wait(300);\nneed(text("#result") && !/loading|undefined/i.test(text("#result")), "#result should show a message when the connection fails. It shows: " + text("#result"));\nneed(!find("#go").disabled, "Turn #go back on after an error.");')],
                 html=WEATHER_PAGE % (STYLE, """  result.textContent = "Loading…";
  go.disabled = true;
  try {
    const response = await fetch("/api/weather?city=" + encodeURIComponent(city.value));
    const data = await response.json();
    result.textContent = response.ok
      ? `${data.city}, ${data.country}: ${data.temperature} °C, wind ${data.wind} km/h`
      : data.error;
  } catch {
    result.textContent = "Can't connect. Try again.";
  } finally {
    go.disabled = false;
  }""")),
        ], WEATHER_SETUP)


# ================================================================== 2. currency
MONEY_PAGE = """<!DOCTYPE html>
<title>Currency converter</title>
%s
<h1>Currency converter</h1>
<form id="convert">
  <input id="amount" type="number" value="100" min="0" step="any" aria-label="Amount">
  <select id="from" aria-label="From"></select>
  <select id="to" aria-label="To"></select>
  <button id="go">Convert</button>
</form>
<p id="result" role="status"></p>

<script>
%s
</script>
"""

MONEY_HEAD = """from flask import Flask, request
import requests
import time

app = Flask(__name__)
API = "https://api.frankfurter.dev/v1"
"""

MONEY_1 = MONEY_HEAD + """

def fetch(path, params=None):
    response = requests.get(API + path, params=params, timeout=5)
    response.raise_for_status()
    return response.json()


@app.get("/api/currencies")
def currencies():
    try:
        names = fetch("/currencies")
    except requests.RequestException:
        return {"error": "The exchange rate service isn't answering."}, 502
    return [{"code": code, "name": name} for code, name in sorted(names.items())]
"""

MONEY_2 = MONEY_1 + """

@app.get("/api/convert")
def convert():
    amount = request.args.get("amount", type=float)
    source = request.args.get("from", "").upper()
    target = request.args.get("to", "").upper()
    if amount is None or not 0 <= amount < 1e12:
        return {"error": "Enter an amount of 0 or more."}, 400
    if not source or not target:
        return {"error": "Choose two currencies."}, 400
    if source == target:
        rate = 1
    else:
        try:
            rate = fetch("/latest", {"base": source, "symbols": target})["rates"][target]
        except requests.HTTPError as err:
            if err.response.status_code == 404:
                return {"error": "Unknown currency."}, 400
            return {"error": "The exchange rate service isn't answering."}, 502
        except requests.RequestException:
            return {"error": "The exchange rate service isn't answering."}, 502
    return {"amount": amount, "from": source, "to": target, "rate": rate, "result": round(amount * rate, 2)}
"""

MONEY_3 = MONEY_1 + """

CACHE_SECONDS = 600
cache = {}  # (from, to) -> (time saved, rate)


def get_rate(source, target):
    if source == target:
        return 1
    saved = cache.get((source, target))
    if saved and time.time() - saved[0] < CACHE_SECONDS:
        return saved[1]
    rate = fetch("/latest", {"base": source, "symbols": target})["rates"][target]
    cache[source, target] = (time.time(), rate)
    return rate


@app.get("/api/convert")
def convert():
    amount = request.args.get("amount", type=float)
    source = request.args.get("from", "").upper()
    target = request.args.get("to", "").upper()
    if amount is None or not 0 <= amount < 1e12:
        return {"error": "Enter an amount of 0 or more."}, 400
    if not source or not target:
        return {"error": "Choose two currencies."}, 400
    try:
        rate = get_rate(source, target)
    except requests.HTTPError as err:
        if err.response.status_code == 404:
            return {"error": "Unknown currency."}, 400
        return {"error": "The exchange rate service isn't answering."}, 502
    except requests.RequestException:
        return {"error": "The exchange rate service isn't answering."}, 502
    return {"amount": amount, "from": source, "to": target, "rate": rate, "result": round(amount * rate, 2)}
"""

MONEY_4 = MONEY_3.replace("""def get_rate(source, target):
    if source == target:
        return 1
""", """def get_rate(source, target):
    \"\"\"Return (rate, stale).\"\"\"
    if source == target:
        return 1, False
""").replace("        return saved[1]\n", "        return saved[1], False\n").replace("""    rate = fetch("/latest", {"base": source, "symbols": target})["rates"][target]
    cache[source, target] = (time.time(), rate)
    return rate
""", """    try:
        rate = fetch("/latest", {"base": source, "symbols": target})["rates"][target]
    except requests.RequestException:
        if saved:
            return saved[1], True
        raise
    cache[source, target] = (time.time(), rate)
    return rate, False
""").replace("        rate = get_rate(", "        rate, stale = get_rate(").replace('"result": round(amount * rate, 2)}', '"result": round(amount * rate, 2), "stale": stale}')

MONEY_SETUP = """
def good(net, rate=0.9):
    net.reply("/currencies", {"USD": "United States Dollar", "EUR": "Euro", "GBP": "British Pound"})
    net.reply("/latest", lambda q: {"amount": 1.0, "base": q.get("base", "EUR"), "date": "2026-12-24", "rates": {c: rate for c in q.get("symbols", "").split(",")}})
"""

MONEY_MOCK = """mock("GET", "/api/currencies", () => ({ json: [{ code: "EUR", name: "Euro" }, { code: "GBP", name: "British Pound" }, { code: "USD", name: "United States Dollar" }] }));
mock("GET", "/api/convert", () => ({ json: { amount: 50, from: "USD", to: "EUR", rate: 0.9, result: 45.5, stale: false } }));"""

project("currency", "Currency converter", "Medium", ["Frankfurter"],
        "Convert money using real exchange rates. The new ideas are checking input, caching, and staying useful when the outside API is down.",
        MONEY_HEAD + "\n\n# Your routes go here.\n",
        MONEY_PAGE % (STYLE, '// Your code goes here.'),
        [
            step("List the currencies", """`https://api.frankfurter.dev/v1/currencies` returns an object:

```
{"USD": "United States Dollar", "EUR": "Euro", ...}
```

A drop-down needs an ordered list, so reshape it. Add `GET /api/currencies` that returns a list **sorted by code**:

```
[{"code": "EUR", "name": "Euro"}, {"code": "USD", "name": "United States Dollar"}]
```

Changing an outside API's format into your own is called an **adapter**. If you ever switch provider, only this function changes.

Use a timeout, and return `502` with an `error` message if Frankfurter fails.""",
                 [("Returns a sorted list", 'good(net)\nbody = call("GET", "/api/currencies").data()\nneed(body == [{"code": "EUR", "name": "Euro"}, {"code": "GBP", "name": "British Pound"}, {"code": "USD", "name": "United States Dollar"}], f"Got {body}")'),
                  ("Uses a timeout", 'good(net)\ncall("GET", "/api/currencies").expect(200)\nneed(all(c["timeout"] for c in net.calls), "Pass timeout=5 to requests.get.")'),
                  ("Gives 502 when Frankfurter is down", 'net.fail("frankfurter")\ncall("GET", "/api/currencies").error(502)'),
                  ("Gives 502 when Frankfurter returns an error", 'net.reply("frankfurter", {"message": "oops"}, 503)\ncall("GET", "/api/currencies").error(502)')],
                 app=MONEY_1),
            step("Convert, and check the input", """Add `GET /api/convert?amount=50&from=USD&to=EUR`. Get the rate from `/latest?base=USD&symbols=EUR`, under `rates`. Return:

```
{"amount": 50, "from": "USD", "to": "EUR", "rate": 0.9, "result": 45.0}
```

Round `result` to 2 decimals. Accept lower-case codes, and send capitals back.

Never trust input. Return **`400`** with an `error` when:

- `amount` is missing, isn't a number, or is negative. Watch out for `nan` and `inf`: Python's `float()` accepts both.
- `from` or `to` is missing.
- the currency doesn't exist. Frankfurter answers `404`, but it's the caller's mistake, so it's a `400` from you.

If both currencies are the same, the rate is 1. Answer without calling Frankfurter.

`request.args.get("amount", type=float)` gives `None` if it can't convert the text.""",
                 [("Converts an amount", 'good(net)\nbody = call("GET", "/api/convert?amount=50&from=USD&to=EUR").data()\nneed({k: body.get(k) for k in ("amount", "from", "to", "rate", "result")} == {"amount": 50, "from": "USD", "to": "EUR", "rate": 0.9, "result": 45}, f"Got {body}")'),
                  ("Rounds to 2 decimals", 'good(net, 0.93502)\nbody = call("GET", "/api/convert?amount=19.99&from=USD&to=EUR").data()\nneed(body["result"] == 18.69, f"Expected 18.69, got {body[\'result\']}")'),
                  ("Accepts lower-case codes", 'good(net)\nbody = call("GET", "/api/convert?amount=1&from=usd&to=eur").data()\nneed((body["from"], body["to"]) == ("USD", "EUR"), f"Got {body}")'),
                  ("Rejects bad amounts", 'good(net)\nfor bad in ("", "amount=abc&", "amount=-1&", "amount=nan&", "amount=inf&"):\n    r = call("GET", f"/api/convert?{bad}from=USD&to=EUR")\n    need(r.status == 400, f"With {bad or \'no amount\'} expected status 400, got {r.status}")\n    r.error(400)'),
                  ("Accepts zero", 'good(net)\nneed(call("GET", "/api/convert?amount=0&from=USD&to=EUR").data()["result"] == 0, "0 is a valid amount.")'),
                  ("Rejects missing currencies", 'good(net)\ncall("GET", "/api/convert?amount=5&from=USD").error(400)\ncall("GET", "/api/convert?amount=5&to=USD").error(400)'),
                  ("Unknown currency gives 400", 'good(net)\nnet.reply("/latest", {"message": "not found"}, 404)\ncall("GET", "/api/convert?amount=5&from=USD&to=ZZZ").error(400)'),
                  ("Same currency needs no call", 'good(net)\nneed(call("GET", "/api/convert?amount=5&from=USD&to=USD").data()["result"] == 5, "Expected 5")\nneed(not net.calls, "There\'s no need to call Frankfurter for the same currency.")'),
                  ("Gives 502 when Frankfurter is down", 'net.fail("frankfurter")\ncall("GET", "/api/convert?amount=5&from=USD&to=EUR").error(502)')],
                 app=MONEY_2),
            step("Cache the rates", """These rates change once per working day, yet you fetch one for every conversion. That's slow for your users and rude to a free service.

A **cache** keeps recent answers. Remember each rate for **10 minutes**, using a dict outside your functions:

```python
cache = {}  # (from, to) -> (time saved, rate)
```

Before calling Frankfurter, look for an entry less than 600 seconds old. Use `time.time()` for the clock, since the checks move it forward.

- Cache the **rate**, not the converted amount, so any amount can reuse it.
- Don't cache failures, or one bad moment lasts 10 minutes.

Interviewers often ask what happens with two servers. Each has its own dict, so they'd need a shared cache such as Redis.""",
                 [("The second conversion makes no call", 'good(net)\ncall("GET", "/api/convert?amount=5&from=USD&to=EUR").expect(200)\nbody = call("GET", "/api/convert?amount=10&from=USD&to=EUR").data()\nneed(net.count("/latest") == 1, f"Expected 1 call for the same pair, got {net.count(\'/latest\')}")\nneed(body["result"] == 9, f"10 at 0.9 should be 9, got {body[\'result\']}. Cache the rate, not the result.")'),
                  ("Different pairs are kept apart", 'good(net)\ncall("GET", "/api/convert?amount=5&from=USD&to=EUR").expect(200)\nnet.reply("/latest", lambda q: {"rates": {q["symbols"]: 0.5}})\nfor pair in ("from=USD&to=GBP", "from=EUR&to=USD"):\n    need(call("GET", "/api/convert?amount=10&" + pair).data()["result"] == 5, f"{pair} used the rate of another pair.")'),
                  ("Rates expire after 10 minutes", 'good(net)\ncall("GET", "/api/convert?amount=5&from=USD&to=EUR").expect(200)\nwait(590)\ncall("GET", "/api/convert?amount=5&from=USD&to=EUR").expect(200)\nneed(net.count("/latest") == 1, "The rate should still be cached after 590 seconds.")\nwait(20)\ngood(net, 0.8)\nbody = call("GET", "/api/convert?amount=10&from=USD&to=EUR").data()\nneed(body["result"] == 8, "After 610 seconds, fetch the rate again.")'),
                  ("Failures aren't cached", 'net.fail("frankfurter")\ncall("GET", "/api/convert?amount=5&from=USD&to=EUR").error(502)\ngood(net)\ncall("GET", "/api/convert?amount=5&from=USD&to=EUR").expect(200)')],
                 app=MONEY_3),
            step("Fall back to an old rate", """If Frankfurter goes down after your cache expires, you return `502`. But you still have a rate that's 11 minutes old, and that's better than nothing.

- When a fetch fails and you have an **expired** rate, use it.
- Tell the caller. Add `"stale": true` to the response when the rate is an old one, and `"stale": false` otherwise.
- With no saved rate at all, still return `502`.

This is **graceful degradation**: do a bit less instead of failing. Being honest about it matters, because someone may be making a decision with that number.""",
                 [("Fresh rates aren't stale", 'good(net)\nneed(call("GET", "/api/convert?amount=5&from=USD&to=EUR").data().get("stale") is False, "Add \\"stale\\": false to a normal response.")'),
                  ("Uses the old rate when Frankfurter is down", 'good(net)\ncall("GET", "/api/convert?amount=5&from=USD&to=EUR").expect(200)\nwait(700)\nnet.fail("frankfurter")\nbody = call("GET", "/api/convert?amount=10&from=USD&to=EUR").data()\nneed(body["result"] == 9 and body.get("stale") is True, f"Expected 9 and stale true, got {body}")'),
                  ("Recovers when Frankfurter is back", 'good(net)\ncall("GET", "/api/convert?amount=5&from=USD&to=EUR").expect(200)\nwait(700)\nnet.fail("frankfurter")\ncall("GET", "/api/convert?amount=5&from=USD&to=EUR").expect(200)\ngood(net, 0.7)\nbody = call("GET", "/api/convert?amount=10&from=USD&to=EUR").data()\nneed(body["result"] == 7 and body.get("stale") is False, f"Expected the new rate and stale false, got {body}")'),
                  ("Still 502 with nothing saved", 'net.fail("frankfurter")\ncall("GET", "/api/convert?amount=5&from=USD&to=EUR").error(502)')],
                 app=MONEY_4),
            step("Build the page", """In **page.html**:

1. **When the page loads**, fetch `/api/currencies` and fill both drop-downs. Each `<option>` has the code as its `value`. Choose `USD` in `#from` and `EUR` in `#to`.
2. **When the form is submitted**, call `/api/convert` and show the result in `#result`, for example `50 USD = 45.5 EUR`.
3. If your API returns an error, show its message.
4. If `stale` is true, add a note containing the word `old`, such as `(using an old rate)`.

Useful pieces:

```js
select.add(new Option("USD: United States Dollar", "USD"));
const query = new URLSearchParams({ amount: 50, from: "USD", to: "EUR" });
fetch("/api/convert?" + query);
```

`URLSearchParams` encodes everything for you.""",
                 page=[("Fills both drop-downs", MONEY_MOCK, 'await until(() => find("#from").options.length >= 3 && find("#to").options.length >= 3, "Both drop-downs should list the 3 currencies.");\nawait until(() => find("#from").value === "USD" && find("#to").value === "EUR", "Start with USD in #from and EUR in #to. Now: " + find("#from").value + ", " + find("#to").value);'),
                       ("Converts when submitted", MONEY_MOCK, 'await until(() => find("#to").value === "EUR", "Fill the drop-downs first.");\ntype("#amount", "50"); submit("#convert");\nawait until(() => text("#result").includes("45.5"), "#result should show 45.5. It shows: " + text("#result"));\nconst q = calls.find((c) => c.path === "/api/convert").query;\nneed(Number(q.amount) === 50 && q.from === "USD" && q.to === "EUR", "Your API was called with " + JSON.stringify(q));\nneed(!/\\bold\\b/i.test(text("#result")), "Only mention an old rate when stale is true.");'),
                       ("Shows API errors", MONEY_MOCK + '\nmock("GET", "/api/convert", () => ({ status: 400, json: { error: "Enter an amount of 0 or more." } }));', 'await until(() => find("#to").value === "EUR", "Fill the drop-downs first.");\nsubmit("#convert");\nawait until(() => text("#result").includes("Enter an amount of 0 or more."), "#result should show the error from your API. It shows: " + text("#result"));'),
                       ("Mentions an old rate", MONEY_MOCK + '\nmock("GET", "/api/convert", () => ({ json: { amount: 100, from: "USD", to: "EUR", rate: 0.9, result: 90, stale: true } }));', 'await until(() => find("#to").value === "EUR", "Fill the drop-downs first.");\nsubmit("#convert");\nawait until(() => /\\bold\\b/i.test(text("#result")), "When stale is true, #result should say the rate is old. It shows: " + text("#result"));')],
                 html=MONEY_PAGE % (STYLE, """const $ = (id) => document.getElementById(id);

async function getJson(url) {
  const response = await fetch(url);
  const data = await response.json();
  if (!response.ok) throw new Error(data.error);
  return data;
}

async function loadCurrencies() {
  try {
    for (const { code, name } of await getJson("/api/currencies")) {
      $("from").add(new Option(`${code}: ${name}`, code));
      $("to").add(new Option(`${code}: ${name}`, code));
    }
    $("from").value = "USD";
    $("to").value = "EUR";
  } catch (err) {
    $("result").textContent = err.message;
  }
}

$("convert").addEventListener("submit", async (event) => {
  event.preventDefault();
  $("result").textContent = "Loading…";
  $("go").disabled = true;
  try {
    const query = new URLSearchParams({ amount: $("amount").value, from: $("from").value, to: $("to").value });
    const c = await getJson("/api/convert?" + query);
    $("result").textContent = `${c.amount} ${c.from} = ${c.result} ${c.to}${c.stale ? " (using an old rate)" : ""}`;
  } catch (err) {
    $("result").textContent = err.message;
  } finally {
    $("go").disabled = false;
  }
});

loadCurrencies();""")),
        ], MONEY_SETUP)


# ================================================================== 3. reading list
BOOKS_PAGE = """<!DOCTYPE html>
<title>Reading list</title>
%s
<h1>Reading list</h1>
<ul id="books"></ul>

<h2>Find a book</h2>
<form id="search">
  <input id="q" placeholder="Title or author" aria-label="Title or author">
  <button>Search</button>
</form>
<p id="message" role="status"></p>
<ul id="found"></ul>

<script>
%s
</script>
"""

BOOKS_HEAD = """from flask import Flask, request
import requests

app = Flask(__name__)
"""

BOOKS_1 = BOOKS_HEAD + """

@app.get("/api/search")
def search():
    q = request.args.get("q", "").strip()
    if not q:
        return {"error": "Type something to search for."}, 400
    try:
        response = requests.get("https://openlibrary.org/search.json", timeout=10, params={
            "q": q, "limit": 5, "fields": "key,title,author_name,first_publish_year"})
        response.raise_for_status()
        docs = response.json()["docs"]
    except requests.RequestException:
        return {"error": "Open Library isn't answering. Try again soon."}, 502
    return [{"key": d["key"], "title": d["title"], "author": (d.get("author_name") or ["Unknown"])[0],
             "year": d.get("first_publish_year")} for d in docs]
"""

BOOKS_2 = BOOKS_1 + """

books = []


@app.get("/api/books")
def list_books():
    return books


@app.post("/api/books")
def add_book():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return {"error": "Send a JSON object."}, 400
    for field in ("key", "title"):
        if not isinstance(data.get(field), str) or not data[field].strip():
            return {"error": f"{field} is required."}, 400
    if any(b["key"] == data["key"] for b in books):
        return {"error": "That book is already on your list."}, 409
    book = {"id": max((b["id"] for b in books), default=0) + 1, "key": data["key"], "title": data["title"],
            "author": data.get("author") or "Unknown", "done": False}
    books.append(book)
    return book, 201
"""

BOOKS_3 = BOOKS_2.replace("books = []\n", "books = []\nlast_id = 0\n").replace("""    book = {"id": max((b["id"] for b in books), default=0) + 1, """, """    global last_id
    last_id += 1
    book = {"id": last_id, """) + """

def find_book(book_id):
    return next((b for b in books if b["id"] == book_id), None)


@app.patch("/api/books/<int:book_id>")
def update_book(book_id):
    book = find_book(book_id)
    if not book:
        return {"error": "Book not found."}, 404
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not isinstance(data.get("done"), bool):
        return {"error": "done must be true or false."}, 400
    book["done"] = data["done"]
    return book


@app.delete("/api/books/<int:book_id>")
def delete_book(book_id):
    book = find_book(book_id)
    if not book:
        return {"error": "Book not found."}, 404
    books.remove(book)
    return "", 204
"""

BOOKS_JS_4 = """const $ = (id) => document.getElementById(id);

async function api(path, method = "GET", body) {
  const options = { method };
  if (body) {
    options.headers = { "Content-Type": "application/json" };
    options.body = JSON.stringify(body);
  }
  const response = await fetch(path, options);
  const data = response.status === 204 ? null : await response.json();
  if (!response.ok) throw new Error(data.error);
  return data;
}

// Run something that might fail, and show the message if it does.
async function attempt(action) {
  $("message").textContent = "";
  try { await action(); } catch (err) { $("message").textContent = err.message; }
}

function button(text, onclick) {
  const b = document.createElement("button");
  b.textContent = text;
  b.addEventListener("click", () => attempt(onclick));
  return b;
}

async function showBooks() {
  const books = await api("/api/books");
  $("books").replaceChildren(...books.map((book) => {
    const li = document.createElement("li");
    li.append(`${book.title} by ${book.author} `);
    return li;
  }));
}

$("search").addEventListener("submit", (event) => {
  event.preventDefault();
  attempt(async () => {
    const found = await api("/api/search?q=" + encodeURIComponent($("q").value));
    if (!found.length) $("message").textContent = "No books found.";
    $("found").replaceChildren(...found.map((book) => {
      const li = document.createElement("li");
      li.append(`${book.title} by ${book.author} `, button("Add", async () => {
        await api("/api/books", "POST", book);
        await showBooks();
      }));
      return li;
    }));
  });
});

attempt(showBooks);"""

BOOKS_JS_5 = BOOKS_JS_4.replace("""    li.append(`${book.title} by ${book.author} `);
    return li;
""", """    const done = document.createElement("input");
    done.type = "checkbox";
    done.checked = book.done;
    done.addEventListener("change", () => attempt(async () => {
      try { await api("/api/books/" + book.id, "PATCH", { done: done.checked }); }
      catch (err) { done.checked = !done.checked; throw err; }
    }));
    li.append(done, ` ${book.title} by ${book.author} `, button("Remove", async () => {
      await api("/api/books/" + book.id, "DELETE");
      await showBooks();
    }));
    return li;
""")

BOOKS_SETUP = """
DUNE = {"key": "/works/OL893414W", "title": "Dune", "author": "Frank Herbert", "year": 1965}
EMMA = {"key": "/works/OL66554W", "title": "Emma", "author": "Jane Austen", "year": 1815}
def good(net):
    net.reply("openlibrary.org/search.json", {"numFound": 2, "docs": [
        {"key": "/works/OL893414W", "title": "Dune", "author_name": ["Frank Herbert", "Someone Else"], "first_publish_year": 1965},
        {"key": "/works/OL1W", "title": "Anonymous Tales"}]})
"""

BOOKS_MOCK = """const books = [{ id: 1, key: "/works/A", title: "Emma", author: "Jane Austen", done: true }];
mock("GET", "/api/books", () => ({ json: books }));
mock("GET", "/api/search", () => ({ json: [{ key: "/works/B", title: "Dune", author: "Frank Herbert", year: 1965 }] }));
mock("POST", "/api/books", (c) => { const b = { id: 2, done: false, ...c.body }; books.push(b); return { status: 201, json: b }; });
mock("PATCH", "/api/books/1", (c) => { books[0].done = c.body.done; return { json: books[0] }; });
mock("DELETE", "/api/books/1", () => { books.shift(); return { status: 204 }; });"""

project("reading-list", "Reading list", "Medium", ["Open Library"],
        "Search for real books and keep a list. This one adds saving: creating, updating and deleting things through your own REST API. It's close to a typical craft demo.\n\nThe list lives in memory, so it empties when the app restarts. A real app would use a database.",
        BOOKS_HEAD + "\n\n# Your routes go here.\n",
        BOOKS_PAGE % (STYLE, "// Your code goes here."),
        [
            step("Search for books", """Add `GET /api/search?q=dune`. Call `https://openlibrary.org/search.json` with `q`, `limit=5` and `fields=key,title,author_name,first_publish_year`. The books are in `docs`. Return a list like:

```
[{"key": "/works/OL893414W", "title": "Dune", "author": "Frank Herbert", "year": 1965}]
```

Real data has gaps. `author_name` is a list that can hold several names or be **missing**. Use the first name, or `"Unknown"`. A missing year becomes `null`.

- Blank `q`: `400`.
- Open Library fails: `502`. It can be slow, so give it `timeout=10`.""",
                 [("Returns simple book records", 'good(net)\nbody = call("GET", "/api/search?q=dune").data()\nneed(body[0] == {"key": "/works/OL893414W", "title": "Dune", "author": "Frank Herbert", "year": 1965}, f"Got {body[0]}")'),
                  ("Copes with missing authors and years", 'good(net)\nbody = call("GET", "/api/search?q=dune").data()\nneed(body[1] == {"key": "/works/OL1W", "title": "Anonymous Tales", "author": "Unknown", "year": None}, f"Got {body[1]}")'),
                  ("Asks for 5 results and uses a timeout", 'good(net)\ncall("GET", "/api/search?q=the%20hobbit").expect(200)\nc = net.calls[0]\nneed(c["query"].get("q") == "the hobbit" and c["query"].get("limit") == "5", f"The call sent {c[\'query\']}")\nneed(c["timeout"], "Pass timeout=10.")'),
                  ("Blank search gives 400", 'good(net)\ncall("GET", "/api/search?q=%20").error(400)'),
                  ("Gives 502 when Open Library fails", 'net.fail("openlibrary")\ncall("GET", "/api/search?q=dune").error(502)\nnet.reply("openlibrary", {}, 500)\ncall("GET", "/api/search?q=dune").error(502)')],
                 app=BOOKS_1),
            step("Save books", """Now your own data. Keep it in a list outside your functions: `books = []`.

- `GET /api/books` returns every saved book.
- `POST /api/books` takes JSON with `key`, `title` and `author`, and saves it. Return the new book with status **`201`** ("created"):

```
{"id": 1, "key": "/works/OL893414W", "title": "Dune", "author": "Frank Herbert", "done": false}
```

**You** choose the `id`, counting up from 1, and `done` starts as `false`, whatever the caller sends.

Errors:

- Not a JSON object, or `key` or `title` is missing or blank: `400`.
- A book with that `key` is already saved: **`409`** ("conflict").

`request.get_json(silent=True)` gives `None` for a bad body instead of stopping. Valid JSON can still be a list or a number, so check you got a `dict`.""",
                 [("Starts empty", 'body = call("GET", "/api/books").data()\nneed(body == [], f"Expected [], got {body}")'),
                  ("Creates a book with 201", 'body = call("POST", "/api/books", DUNE).data(201)\nneed({k: body.get(k) for k in ("id", "key", "title", "author", "done")} == {"id": 1, "key": DUNE["key"], "title": "Dune", "author": "Frank Herbert", "done": False}, f"Got {body}")'),
                  ("Lists saved books in order", 'call("POST", "/api/books", DUNE).expect(201)\ncall("POST", "/api/books", EMMA).expect(201)\nbody = call("GET", "/api/books").data()\nneed([(b["id"], b["title"]) for b in body] == [(1, "Dune"), (2, "Emma")], f"Got {body}")'),
                  ("Ignores an id or done from the caller", 'body = call("POST", "/api/books", {**DUNE, "id": 99, "done": True}).data(201)\nneed(body["id"] == 1 and body["done"] is False, f"The caller shouldn\'t choose id or done. Got {body}")'),
                  ("Rejects bad input", 'for bad in ({}, {"key": "x"}, {"title": "x"}, {"key": "x", "title": "  "}, {"key": 5, "title": "x"}, [1], 7):\n    r = call("POST", "/api/books", bad)\n    need(r.status == 400, f"With body {bad} expected status 400, got {r.status}" + (f"\\n{r.trace}" if r.trace else ""))\n    r.error(400)\ncall("POST", "/api/books", raw="{not json").error(400)\nneed(call("GET", "/api/books").data() == [], "Rejected books shouldn\'t be saved.")'),
                  ("Duplicate gives 409", 'call("POST", "/api/books", DUNE).expect(201)\ncall("POST", "/api/books", DUNE).error(409)\nneed(len(call("GET", "/api/books").data()) == 1, "The duplicate shouldn\'t be saved.")')],
                 app=BOOKS_2),
            step("Update and delete", """The path can carry an id. Flask passes it to your function as a number:

```python
@app.delete("/api/books/<int:book_id>")
def delete_book(book_id):
```

- `PATCH /api/books/1` with `{"done": true}` changes `done` and returns the book. If `done` isn't `true` or `false`: `400`. (`PATCH` changes part of something, `PUT` replaces it all.)
- `DELETE /api/books/1` removes the book. Return `"", 204`, which means "done, nothing to send back".
- If there's no such book, both return `404`.

One trap: after deleting a book, its id must **never be used again**. Otherwise an old link or an open tab could change the wrong book. `len(books) + 1` gets this wrong, and so does "highest id + 1".""",
                 [("Marks a book as done", 'call("POST", "/api/books", DUNE).expect(201)\nbody = call("PATCH", "/api/books/1", {"done": True}).data()\nneed(body["done"] is True and body["title"] == "Dune", f"Got {body}")\nneed(call("GET", "/api/books").data()[0]["done"] is True, "The change wasn\'t saved.")\nneed(call("PATCH", "/api/books/1", {"done": False}).data()["done"] is False, "It should be possible to set done back to false.")'),
                  ("Rejects a bad done value", 'call("POST", "/api/books", DUNE).expect(201)\nfor bad in ({}, {"done": "yes"}, {"done": 1}, [True]):\n    r = call("PATCH", "/api/books/1", bad)\n    need(r.status == 400, f"With body {bad} expected status 400, got {r.status}")'),
                  ("Deletes a book", 'call("POST", "/api/books", DUNE).expect(201)\ncall("POST", "/api/books", EMMA).expect(201)\ncall("DELETE", "/api/books/1").expect(204)\nneed([b["title"] for b in call("GET", "/api/books").data()] == ["Emma"], "Only Emma should be left.")'),
                  ("Unknown ids give 404", 'call("PATCH", "/api/books/7", {"done": True}).error(404)\ncall("DELETE", "/api/books/7").error(404)'),
                  ("Never reuses an id", 'call("POST", "/api/books", DUNE).expect(201)\ncall("POST", "/api/books", EMMA).expect(201)\ncall("DELETE", "/api/books/2").expect(204)\nbody = call("POST", "/api/books", EMMA).data(201)\nneed(body["id"] == 3, f"Id 2 was deleted, so the next id should be 3. Got {body[\'id\']}")')],
                 app=BOOKS_3),
            step("Search and add from the page", """In **page.html**:

1. When the page loads, fetch `/api/books` and show each one as an `<li>` in `#books`, with its title and author.
2. When `#search` is submitted, call `/api/search` and show each result as an `<li>` in `#found`, with an **Add** button.
3. **Add** sends the book to `POST /api/books`, then updates `#books`.
4. Show any error in `#message`, including the `409` for a duplicate.

Sending JSON needs a method, a header and a body:

```js
await fetch("/api/books", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify(book),
});
```

Build elements with `document.createElement` and `textContent`, since the titles come from outside.

You'll call your API in several places, so write one helper that does the `fetch`, reads the JSON, and throws an `Error` with your API's message if `response.ok` is false.""",
                 page=[("Shows saved books on load", BOOKS_MOCK, 'await until(() => text("#books").includes("Emma") && text("#books").includes("Jane Austen"), "#books should list Emma by Jane Austen. It shows: " + text("#books"));'),
                       ("Searches", BOOKS_MOCK, 'type("#q", "dune & sand"); submit("#search");\nawait until(() => text("#found").includes("Dune") && text("#found").includes("Frank Herbert"), "#found should list Dune by Frank Herbert. It shows: " + text("#found"));\nconst c = calls.find((c) => c.path === "/api/search");\nneed(c.query.q === "dune & sand", "Your API was asked for \\"" + c.query.q + "\\". Use encodeURIComponent.");'),
                       ("Adds a book", BOOKS_MOCK, 'type("#q", "dune"); submit("#search");\nawait until(() => document.querySelector("#found li button"), "Each result needs an Add button.");\nclick("#found li button");\nawait until(() => text("#books").includes("Dune"), "#books should include Dune after adding it.");\nconst c = calls.find((c) => c.method === "POST");\nneed(c.type.startsWith("application/json"), "Send the header Content-Type: application/json.");\nneed(c.body.key === "/works/B" && c.body.title === "Dune" && c.body.author === "Frank Herbert", "The POST sent " + JSON.stringify(c.body));'),
                       ("Shows a duplicate error", BOOKS_MOCK + '\nmock("POST", "/api/books", () => ({ status: 409, json: { error: "That book is already on your list." } }));', 'type("#q", "dune"); submit("#search");\nawait until(() => document.querySelector("#found li button"), "Each result needs an Add button.");\nclick("#found li button");\nawait until(() => text("#message").includes("already on your list"), "#message should show the error from your API. It shows: " + text("#message"));'),
                       ("Treats titles as text, not HTML", BOOKS_MOCK + '\nbooks[0].title = "<b id=evil>X</b>";', 'await until(() => text("#books").includes("X"), "#books should list the book.");\nneed(!document.querySelector("#evil"), "The title was treated as HTML. Use textContent.");')],
                 html=BOOKS_PAGE % (STYLE, BOOKS_JS_4)),
            step("Tick off and remove", """Give each book in `#books`:

- a **checkbox**, ticked when `done` is true. Changing it sends `PATCH` with the new value.
- a **Remove** button that sends `DELETE`, then updates the list.

Two things to get right:

- A `204` has **no body**, so `response.json()` throws. Skip it for that status.
- If the `PATCH` fails, the box now shows something that isn't saved. Put it back and show the message in `#message`. The page should never claim something the server didn't do.

When you're done, ask the tutor to interview you: what would change with a database, several users, or 10,000 books?""",
                 page=[("Shows which books are done", BOOKS_MOCK, 'await until(() => document.querySelector("#books li input[type=checkbox]"), "Each saved book needs a checkbox.");\nneed(find("#books li input[type=checkbox]").checked, "Emma is done, so its box should be ticked.");'),
                       ("Saves a change", BOOKS_MOCK, 'await until(() => document.querySelector("#books li input[type=checkbox]"), "Each saved book needs a checkbox.");\nclick("#books li input[type=checkbox]");\nawait until(() => calls.some((c) => c.method === "PATCH"), "Changing the box should send a PATCH.");\nconst c = calls.find((c) => c.method === "PATCH");\nneed(c.path === "/api/books/1" && c.body.done === false, "Sent " + c.path + " with " + JSON.stringify(c.body));'),
                       ("Removes a book", BOOKS_MOCK, 'await until(() => document.querySelector("#books li button"), "Each saved book needs a Remove button.");\nclick("#books li button");\nawait until(() => !text("#books").includes("Emma"), "Emma should disappear from #books.");\nneed(calls.some((c) => c.method === "DELETE" && c.path === "/api/books/1"), "Remove should send DELETE /api/books/1.");\nawait wait(200);\nneed(!text("#message"), "Removing worked, but #message shows: " + text("#message") + ". A 204 has no JSON to read.");'),
                       ("Undoes the tick if saving fails", BOOKS_MOCK + '\nmock("PATCH", "/api/books/1", () => ({ status: 500, json: { error: "Couldn\'t save." } }));', 'await until(() => document.querySelector("#books li input[type=checkbox]"), "Each saved book needs a checkbox.");\nclick("#books li input[type=checkbox]");\nawait until(() => text("#message").includes("Couldn\'t save."), "#message should show the error.");\nawait until(() => find("#books li input[type=checkbox]").checked, "Put the tick back when saving fails.");')],
                 html=BOOKS_PAGE % (STYLE, BOOKS_JS_5)),
        ], BOOKS_SETUP)


# ================================================================== your own
project("my-app", "Your own app", "Open", ["Any free API"],
        "An empty app with no steps or checks. Pick something from **Free APIs**, build what you like, and ask the tutor when you're stuck.\n\nA good order: look at a real response, write one endpoint, handle its errors, then build the page.\n\nTo practice for a craft demo, give yourself 90 minutes and explain your choices out loud.",
        'from flask import Flask, request\nimport requests\n\napp = Flask(__name__)\n\n\n@app.get("/api/hello")\ndef hello():\n    return {"message": "It works!"}\n',
        """<!DOCTYPE html>
<title>My app</title>
%s
<h1>My app</h1>
<p id="message">Loading…</p>

<script>
async function start() {
  const response = await fetch("/api/hello");
  const data = await response.json();
  document.querySelector("#message").textContent = data.message;
}
start();
</script>
""" % STYLE, [])
