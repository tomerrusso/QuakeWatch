#!/usr/bin/env bash
set -euo pipefail

IMAGE="${1:-quakewatch:ci}"
NAME="quakewatch-e2e"
PORT=5055
BASE="http://localhost:${PORT}"

cleanup() {
  docker rm -f "$NAME" >/dev/null 2>&1 || true
}
trap cleanup EXIT

echo "Starting container from $IMAGE..."
docker run -d --name "$NAME" -p "${PORT}:5000" "$IMAGE"

echo "Waiting for the app to become ready..."
for i in $(seq 1 30); do
  if curl -sf "$BASE/health" >/dev/null; then
    echo "App is up after ${i} attempts"
    break
  fi
  if [ "$i" -eq 30 ]; then
    echo "App did not start in time"
    docker logs "$NAME"
    exit 1
  fi
  sleep 2
done

check() {
  local path="$1" expected="$2"
  local code
  code=$(curl -s -o /dev/null -w "%{http_code}" "$BASE$path")
  if [ "$code" != "$expected" ]; then
    echo "FAIL: $path returned $code (expected $expected)"
    docker logs "$NAME"
    exit 1
  fi
  echo "PASS: $path -> $code"
}

check /health 200
check /ping 200
check /status 200
check /info 200
check / 200
check /does-not-exist 404

echo "Body check: /ping must return pong"
curl -sf "$BASE/ping" | grep -q "pong"
echo "PASS: /ping body"

echo "All E2E checks passed"
