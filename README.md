# Interview practice

A coding-interview practice site that runs on your own computer, with an AI tutor that gives hints instead of answers.

![A problem open in the app, with the code editor in the middle and the tutor on the right](docs/screenshot.png)

- **250 problems** in the NeetCode 250 order, with 5,600+ tests, spaced review and a complexity checker
- **20 timed AI interviews** that grow in phases, ask about your code and score you
- **Web app projects** where you build small apps on real, free APIs, checked step by step
- **Your choice of AI:** Claude Code, a local model, another provider, or none
- **No packages to install.** It uses Python's standard library

## Start

You need [Python 3.12 or newer](https://www.python.org/downloads/) and a clone or download of this repository.

| | |
|---|---|
| Windows | Double-click `start.bat` |
| macOS, Linux | `./start.sh` |
| Anywhere | `python server.py` |

It opens http://127.0.0.1:8765. Close its window or press Ctrl+C to stop.

## Choose the AI

**Claude Code (the default).** [Install it](https://claude.com/claude-code), run `claude` once to sign in, then start the app. There is nothing to configure. The app runs the `claude` command, so it uses your plan or whatever else that command is signed in with.

**Another provider, or a model on your computer.** Anything with an OpenAI-style `/chat/completions` endpoint should work, such as Ollama or LM Studio. Copy `config.example.json` to `config.json` and edit it:

```json
{
  "ai": "openai-compatible",
  "base_url": "http://localhost:11434/v1",
  "models": ["your-model-name"],
  "api_key_env": ""
}
```

If the provider needs a key, put it in an environment variable and give that variable's **name** as `api_key_env`. Don't put the key itself in the file. Small models may struggle with scoring, complexity checks and adding problems, which need answers in an exact format.

**None.** Use `{"ai": "off"}`. Everything except the tutor, complexity checks and adding problems from the page still works, and interviews are scored on correctness alone.

| Setting | Default | |
|---|---|---|
| `port` | `8765` | Where the app runs |
| `ai` | `"claude-code"` | `"claude-code"`, `"openai-compatible"` or `"off"` |
| `models` | `[]` | Names for the model menu; the first is the default. Empty means Claude's Sonnet, Opus and Haiku |
| `base_url` | Ollama's address | Only for `openai-compatible` |
| `api_key_env` | `""` | Only for `openai-compatible` |

## Add your own problems

Press **Add a problem** and paste one, or drop a JSON file into [`packs/`](packs/README.md). Packs can be shared, and don't need an AI.

## Safety and privacy

- **Code runs with no sandbox.** Your solutions run as normal Python on your computer, with a time limit. So does the solution the AI writes when you add a problem. Only use code, packs and problem text you trust.
- The server only listens on your own computer and refuses requests from other websites. Don't expose it to a network.
- Progress, code and chats stay in `data/`, which Git ignores. Back it up if you care about it. When you use the tutor, the problem, your code and the chat go to the AI you chose.

## How it works

```
browser (static/) ──► server.py ──► runner.py       your code, in its own process with a 10 s limit
                          ├───────► ai.py           Claude Code, another provider, or none
                          ├───────► interview_api.py, webapp_api.py
                          └───────► data/*.json     your progress
```

| | |
|---|---|
| `server.py` | Web server, progress, and the tutor's instructions |
| `ai.py`, `settings.py` | The AI helpers and `config.json` |
| `runner.py` | Runs a solution against tests and compares the results |
| `problems.py`, `bank/`, `roadmap.py` | The 250 problems (**spoilers**: tests and solutions) |
| `packs.py`, `packs/` | Problems in their own files |
| `interviews.py`, `interview_api.py` | Interview exercises (**spoilers**), sessions and scoring |
| `webapps.py`, `webapp_api.py`, `webapp_runner.py` | Projects (**spoilers**), checks, and small built-in versions of Flask and requests |
| `tests/` | `python tests/run_all.py` checks every exercise against its reference solution |

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## Credits

Built with [Claude Code](https://claude.com/claude-code). The editor is [CodeMirror 5](https://codemirror.net/5/) (MIT, see `static/vendor`). The problem order follows the [NeetCode 250](https://neetcode.io/practice). This project isn't affiliated with NeetCode, LeetCode or Anthropic.

[MIT license](LICENSE)
