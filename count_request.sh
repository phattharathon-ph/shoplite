#!/usr/bin/env bash

set -euo pipefail

main() {

	local input="$1"
	local results=0

	for i in {1..10}; do
		result="$(curl -s -o /dev/null -w '%{http_code}\n' "$input")"
		if [[ "$result" -eq 200 ]]; then
			((results += 1))
		fi
	done
	echo "$results"
	exit 0

}

main "$@"
