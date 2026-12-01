#!/usr/bin/env bash
# คำอธิบายสั้น ๆ ว่าสคริปต์นี้ทำอะไร
set -euo pipefail

usage() { echo "usage: $0 <arg>" >&2; exit 2; }
die()   { echo "error: $*" >&2; exit 1; }

main() {
  [ $# -eq 1 ] || usage
  local input="$1"
  [ -f "$input" ] || die "ไม่พบไฟล์ $input"

  local total=$(zcat -f "$input" | wc -l)
  local range=$(awk '$9 >= 500 && $9 <600' "$input" | wc -l)
  local tops=$(awk '{print $1}' "$input" | sort -rn | uniq -c | sort -rn | head -5 | awk '{print $1, $2}')
  local topspath="$(awk '$9 ~ /^5/ {print $7}' "$input" | sort | uniq -c | sort -k1,1rn -k2,2 | head -3 | awk '{print $1, $2}')"
#  local topspathcount=$(zcat -f "$input" | awk '$9 >= 500 && $9 <600{print $9}' | wc -l)
  
  echo "TOTAL $total"
  echo "5XX $range"
  echo "TOP_IPS"
  echo "$tops"
  echo "TOP_5XX_PATHS"
  echo "$topspath"
}

main "$@"
