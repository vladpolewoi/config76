#!/bin/bash
# Waybar module: NVIDIA GPU load. Text = utilization %, tooltip = VRAM, temp, power.
ICON=$'\U000f08ae'  # nf-md-expansion_card

q=$(nvidia-smi --query-gpu=utilization.gpu,memory.used,memory.total,temperature.gpu,power.draw,name \
      --format=csv,noheader,nounits 2>/dev/null | head -1)
if [[ -z "$q" ]]; then
  printf '{"text":"%s --","tooltip":"nvidia-smi unavailable","class":"error"}\n' "$ICON"
  exit 0
fi

IFS=',' read -r util used total temp power name <<<"$q"
util=${util// /}; used=${used// /}; total=${total// /}; temp=${temp// /}
power=${power// /}; name=${name# }

class=""
(( util >= 90 )) && class="crit" || { (( util >= 60 )) && class="warn"; }

tip="$name\nVRAM ${used} / ${total} MiB\n${temp}°C · ${power%.*} W"
printf '{"text":"%s %s%%","tooltip":"%s","class":"%s","percentage":%s}\n' \
  "$ICON" "$util" "$tip" "$class" "$util"
