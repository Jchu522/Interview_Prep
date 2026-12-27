# Contributing

You need Python 3.12 or newer and nothing else. There are no packages to install and no build step.

```
python server.py            # start the app
python tests/run_all.py     # run every check
```

After changing a `.py` file, start the app again; it replaces the older copy. Changes in `static/` only need a page refresh. To test without touching your own progress, set `PRACTICE_DATA` to another folder and `PRACTICE_PORT` to another port.

## Common changes

- **Add a problem:** add a file to `packs/`. See [packs/README.md](packs/README.md).
- **Add an AI helper:** add a class to `ai.py`. The top of that file says what it needs, and `tests/check_app.py` shows how to test one without an account.
- **Change how the tutor behaves:** edit `COMMON` and `MODES` in `server.py`, or the prompts at the top of `interview_api.py` and `webapp_api.py`.
- **Add tests to a built-in problem:** edit `tests/make_tests.py`, then run it with `--write`. It only writes answers that two different solutions agree on.

## Before opening a pull request

- `python tests/run_all.py` passes.
- Problem statements are in your own words, not copied from another site.
- The app still runs on the standard library alone.
- Nothing from `data/` or `config.json` is included. Git ignores both.
