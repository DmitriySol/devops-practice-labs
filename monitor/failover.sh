#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."
compose=(docker compose -f web/compose.yaml)
base=http://127.0.0.1:8080
get() { curl --fail --silent --show-error --max-time 4 "$base/$1"; }

wait_for_pair() {
    local phase=$1 first=0 second=0 instance
    for ((i=0; i<25; i++)); do
        instance=$(get instance.txt) || instance=unavailable
        echo "$phase: $instance"
        case "$instance" in
            site) first=1 ;;
            site-b) second=1 ;;
        esac
        if ((first && second)); then return 0; fi
        sleep 1
    done
    echo "Expected responses from both Apache instances" >&2
    return 1
}

"${compose[@]}" up -d
wait_for_pair baseline
trap '"${compose[@]}" start site' EXIT
"${compose[@]}" stop site
for ((i=1; i<=10; i++)); do
    instance=$(get instance.txt)
    page=$(get index.html)
    if [[ "$instance" != site-b || "$page" != *"The demo web service is online."* ]]; then
        echo "Unexpected response on sample $i (instance=$instance)" >&2
        exit 1
    fi
    echo "outage $i/10: $instance served the expected site"
    sleep 0.5
done
"${compose[@]}" start site
trap - EXIT
wait_for_pair recovery
echo "PASS: both instances observed again after recovery"
