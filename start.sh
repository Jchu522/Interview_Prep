#!/bin/sh
# Starts the app on macOS and Linux with the first Python that is new enough.
cd "$(dirname "$0")" || exit 1
for py in python3 python3.14 python3.13 python3.12 python; do
  if "$py" -c 'import sys; sys.exit(sys.version_info < (3, 12))' >/dev/null 2>&1; then
    exec "$py" server.py "$@"
  fi
done
echo "This app needs Python 3.12 or newer: https://www.python.org/downloads/" >&2
exit 1
