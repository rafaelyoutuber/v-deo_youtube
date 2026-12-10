# Gera fx_times.json (pops das caixas de vidro + troca REENCONTRO -> BOA VIAGEM) a partir do overlay.
import json, sys
sys.argv = ["overlay.py", "0", "0"]
import overlay as O
json.dump({"pops": O.POP_TIMES + [c[0] for c in O.CT], "switch": O.SWITCH}, open(f"{O.B}/fx_times.json", "w"))
print(O.POP_TIMES, O.SWITCH)
