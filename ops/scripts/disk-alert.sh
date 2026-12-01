#!/usr/bin/env bash
# คำอธิบายสั้น ๆ ว่าสคริปต์นี้ทำอะไร
set -euo pipefail

usage() { echo "usage: $0 <1-100>" >&2; exit 2; }

main() {
  local input="${1:-}"
  if [[ ! $input =~ ^[0-9]+$ ]] || [ "$input" -lt 1 ] || [ "$input" -gt 100 ]; then 
	  usage 
  fi
  
  local countalert=0
  while read -r mount pct; do
	  if [ "${pct%\%}" -ge "$input" ]; then
		echo "ALERT $mount $pct"
		((countalert++))
	  fi
  done < <(df -P | awk 'NR>1 {print $6, $5}')

  if [ "$countalert" -gt 0 ]; then
	  exit 1
  fi
  exit 0
}

main "$@"
