#!/usr/bin/env bash
# Brand Namer — Two-Mode Domain Availability Checker (Bulk RDAP + Deep WHOIS)
set -euo pipefail

usage() {
  cat <<'EOF'
Usage:
  Finalist deep sweep (14 TLDs by default, DNS + RDAP + WHOIS metadata):
    check-domains.sh <name> [tlds]
    Example: check-domains.sh acme "com io co ca ai app dev net org"

  Fast parallel bulk screening (1-2 primary TLDs, RDAP + DNS only — avoids WHOIS rate limits):
    check-domains.sh --bulk "<tlds>" <name1> <name2> ...
    printf "name1\nname2\n" | check-domains.sh --bulk-stdin "<tlds>"
    Example: check-domains.sh --bulk "com app" kova velis taro

Distinguishes unregistered domains from parked domains with empty DNS.
EOF
}

if [ "${1:-}" = "-h" ] || [ "${1:-}" = "--help" ] || [ $# -lt 1 ]; then
  usage
  exit $([ $# -lt 1 ] && [ "${1:-}" != "-h" ] && [ "${1:-}" != "--help" ] && echo 1 || echo 0)
fi

extract_whois_field() {
  local raw="$1"
  local pattern="$2"
  printf '%s\n' "$raw" | grep -iE "$pattern" | head -n 1 | sed -E 's/^[^:]*:[[:space:]]*//' | tr -d '\r' | cut -c 1-40 || true
}

rdap_status_code() {
  local domain="$1"
  local code="000"
  if command -v curl >/dev/null 2>&1; then
    code="$(curl -sSL -o /dev/null -w "%{http_code}" --max-time 6 "https://rdap.org/domain/${domain}" 2>/dev/null || echo "000")"
    if [ "$code" = "429" ]; then
      sleep 1
      code="$(curl -sSL -o /dev/null -w "%{http_code}" --max-time 6 "https://rdap.org/domain/${domain}" 2>/dev/null || echo "000")"
    fi
  fi
  printf '%s' "$code"
}

check_one_bulk() {
  local domain="$1"
  local dns=""
  if command -v dig >/dev/null 2>&1; then
    dns="$(dig +short "$domain" A 2>/dev/null | head -n 1 || true)"
  fi
  if [ -n "$dns" ]; then
    printf "%-28s ACTIVE (DNS: %s)\n" "$domain" "$dns"
    return 0
  fi
  local rdap_code
  rdap_code="$(rdap_status_code "$domain")"
  if [ "$rdap_code" = "404" ]; then
    printf "%-28s LIKELY AVAILABLE (no DNS + RDAP 404; verify WHOIS for finalists)\n" "$domain"
  elif [ "$rdap_code" = "200" ]; then
    printf "%-28s REGISTERED / PARKED (no DNS; RDAP HTTP 200)\n" "$domain"
  else
    printf "%-28s UNKNOWN / VERIFY (no DNS; RDAP HTTP %s)\n" "$domain" "$rdap_code"
  fi
}

if [ "${1:-}" = "--bulk" ] || [ "${1:-}" = "--bulk-stdin" ]; then
  MODE="$1"
  shift
  if [ $# -lt 1 ]; then
    usage >&2
    exit 1
  fi
  TLDS="$1"
  shift

  NAMES=()
  if [ "$MODE" = "--bulk" ]; then
    if [ $# -lt 1 ]; then
      usage >&2
      exit 1
    fi
    NAMES=("$@")
  else
    while IFS= read -r line; do
      line="$(printf '%s' "$line" | tr -d '\r' | xargs)"
      [ -n "$line" ] && NAMES+=("$line")
    done
  fi

  DOMAINS=()
  for name in "${NAMES[@]}"; do
    if ! [[ "$name" =~ ^[a-zA-Z0-9-]+$ ]]; then
      echo "Skipping invalid domain label: '$name'" >&2
      continue
    fi
    for tld in $TLDS; do
      DOMAINS+=("${name}.${tld}")
    done
  done

  echo "=== Bulk RDAP Domain Screen (${#DOMAINS[@]} domains; TLDs: $TLDS) ==="
  echo "Checked: $(date -u '+%Y-%m-%d %H:%M UTC')"
  echo ""

  export -f rdap_status_code check_one_bulk
  printf '%s\n' "${DOMAINS[@]}" | xargs -P 6 -I {} bash -c 'check_one_bulk "$@"' _ {}
  exit 0
fi

NAME="$1"
TLDS="${2:-com io co ca net org ai app dev tech cloud xyz me cc}"

if ! [[ "$NAME" =~ ^[a-zA-Z0-9-]+$ ]]; then
  echo "Error: invalid domain label '$NAME' (use alphanumeric and hyphens only)." >&2
  exit 1
fi

echo "=== Deep Domain Availability Report: $NAME ==="
echo "Checked: $(date -u '+%Y-%m-%d %H:%M UTC')"
echo ""

for tld in $TLDS; do
  domain="${NAME}.${tld}"

  dns=""
  if command -v dig >/dev/null 2>&1; then
    dns="$(dig +short "$domain" A 2>/dev/null | head -n 1 || true)"
  fi

  rdap_code="$(rdap_status_code "$domain")"

  whois_result=""
  if command -v whois >/dev/null 2>&1; then
    whois_result="$(whois "$domain" 2>/dev/null || true)"
  fi

  whois_no_match=0
  if printf '%s\n' "$whois_result" | grep -qiE "no match|not found|domain not found|no data found|no entries found|status:[[:space:]]*free|status:[[:space:]]*available|is free"; then
    whois_no_match=1
  fi

  created="$(extract_whois_field "$whois_result" '^[[:space:]]*(creation date|created|registered on):')"
  expiry="$(extract_whois_field "$whois_result" '^[[:space:]]*(registry expiry date|expiry date|expiration date|paid-till|expires):')"
  registrar="$(extract_whois_field "$whois_result" '^[[:space:]]*registrar:')"

  meta=""
  if [ -n "$created" ] || [ -n "$expiry" ] || [ -n "$registrar" ]; then
    meta=" | Created: ${created:-unknown} | Expires: ${expiry:-unknown} | ${registrar:-unknown}"
  fi

  if [ "$rdap_code" = "404" ] && [ "$whois_no_match" -eq 1 ]; then
    status="LIKELY AVAILABLE (RDAP 404 + WHOIS no-match)"
  elif [ "$rdap_code" = "404" ] && [ -z "$meta" ] && [ -z "$dns" ]; then
    status="LIKELY AVAILABLE (RDAP 404; verify registrar)"
  elif [ "$whois_no_match" -eq 1 ] && [ "$rdap_code" != "200" ] && [ -z "$dns" ]; then
    status="LIKELY AVAILABLE (WHOIS no-match; RDAP HTTP ${rdap_code})"
  elif [ -n "$dns" ]; then
    status="ACTIVE (DNS: ${dns}; RDAP HTTP ${rdap_code})${meta}"
  elif [ "$rdap_code" = "200" ] || [ -n "$meta" ]; then
    status="REGISTERED / PARKED (no DNS A-record; RDAP HTTP ${rdap_code})${meta}"
  else
    status="UNKNOWN / VERIFY MANUALLY (no DNS; RDAP HTTP ${rdap_code}; WHOIS inconclusive)"
  fi

  printf "%-25s %s\n" "$domain" "$status"
done
