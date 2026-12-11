#!/usr/bin/env bash
# Lichte gezondheidscontrole voor een VM van het PixelPeak-lab.
# Gebruik: sudo bash scripts/healthcheck.sh
# Toont uptime, geheugen, schijf, de status van Docker en Tailscale en alle
# containers. Eindigt met exitcode 1 als iets niet in orde is. Geen
# geheimen en geen publieke IP-adressen in de uitvoer.
set -u
problemen=0

echo "== $(hostname) $(date -Is)"
echo "uptime : $(uptime -p)"

read -r totaal gebruikt vrij gedeeld cache beschikbaar < <(free -m | awk '/^Mem:/ {print $2,$3,$4,$5,$6,$7}')
echo "RAM    : totaal ${totaal} MiB, gebruikt ${gebruikt} MiB, beschikbaar ${beschikbaar} MiB"
if [ "$beschikbaar" -lt $((totaal / 10)) ]; then
  echo "PROBLEEM: minder dan 10% geheugen beschikbaar"; problemen=1
fi

echo "swap   : $(free -m | awk '/^Swap:/ {print $3" van "$2" MiB gebruikt"}')"
echo "schijf : $(df -h / | awk 'NR==2 {print $3" van "$2" gebruikt ("$5")"}')"

for dienst in docker tailscaled; do
  if systemctl is-active --quiet "$dienst"; then
    echo "dienst : $dienst actief"
  else
    echo "PROBLEEM: $dienst niet actief"; problemen=1
  fi
done

if command -v tailscale >/dev/null 2>&1; then
  echo "tailscale-ip: $(tailscale ip -4 2>/dev/null | head -n1)"
fi

echo "containers:"
if command -v docker >/dev/null 2>&1; then
  while IFS=$'\t' read -r naam status; do
    [ -z "$naam" ] && continue
    case "$status" in
      Up*unhealthy*) echo "  PROBLEEM $naam: $status"; problemen=1 ;;
      Up*)           echo "  ok       $naam: $status" ;;
      *)             echo "  PROBLEEM $naam: $status"; problemen=1 ;;
    esac
  done < <(docker ps -a --format '{{.Names}}\t{{.Status}}')
fi

if [ "$problemen" -eq 0 ]; then
  echo "RESULTAAT: in orde"
else
  echo "RESULTAAT: aandacht nodig"
fi
exit "$problemen"
