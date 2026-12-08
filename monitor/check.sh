#!/usr/bin/env bash
set -eu
url=${1:-http://127.0.0.1:8080/health.txt}
if body=$(curl --fail --silent --show-error --max-time 5 "$url") && [[ "$body" == healthy ]]; then
  echo "OK $url"
else
  echo "FAIL $url" >&2
  exit 1
fi
