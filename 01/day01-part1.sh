#!/bin/bash

cd "$(dirname "$0")" || exit 1
INPUT="${1:-input-sample.txt}"

if [ ! -f "${INPUT}" ]; then
  echo "${INPUT} doesn't exist!" >&2
  exit 1
fi

TOP3=$(cat "${INPUT}" | sort | uniq -c | sort -rh | head -n 3 | cut -w -f3)
echo $((${TOP3//$'\n'/ * }))
LOW3=$(cat "${INPUT}" | sort | uniq -c | sort -h | head -n 3 | cut -w -f3)
echo $((${LOW3//$'\n'/ * }))
