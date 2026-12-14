#!/usr/bin/env bash
# Lance l'environnement de développement : Postgres, Redis, Flask (:5001) et Vite (:5173).
# Ctrl+C arrête Flask et Vite ; les conteneurs restent démarrés (docker compose stop pour les arrêter).
set -euo pipefail
cd "$(dirname "$0")"

docker compose up -d --wait
(cd backend && uv run flask --app app db upgrade)
[[ -d frontend/node_modules ]] || (cd frontend && npm install)

pids=()

cleanup() {
  trap - EXIT INT TERM HUP
  for pid in "${pids[@]}"; do
    kill -- "-$pid" 2>/dev/null || true # tout le groupe : uv et npm lancent des sous-processus
  done
  wait
}
trap cleanup EXIT
trap 'exit 130' INT TERM HUP

# Chaque tâche de fond a son propre groupe de processus, pour pouvoir l'arrêter en entier.
set -m
(cd backend && exec uv run flask --app app run --debug --port 5001) </dev/null &
pids+=($!)
# --strictPort : sur un autre port que 5173, PUBLIC_URL ne serait plus bon.
(cd frontend && exec npm run dev -- --strictPort) </dev/null &
pids+=($!)

# Si l'un des deux s'arrête, on arrête l'autre (bash 3.2 de macOS n'a pas « wait -n »).
while kill -0 "${pids[0]}" 2>/dev/null && kill -0 "${pids[1]}" 2>/dev/null; do
  sleep 1
done
echo "Un des serveurs s'est arrêté, arrêt de l'autre." >&2
exit 1
