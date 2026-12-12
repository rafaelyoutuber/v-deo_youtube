# Gera fx_times.json (pops das caixas de vidro + trocas do texto grande) a partir do overlay.
import json, sys
sys.argv = ["overlay.py", "0", "0"]
import overlay as O
json.dump({"pops": O.POP_TIMES + [c[0] for c in O.CT], "switches": [O.SW0, O.SW1, O.SW2]}, open(f"{O.B}/fx_times.json", "w"))
print(O.POP_TIMES, O.SW0, O.SW1, O.SW2)
