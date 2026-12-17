import json, sys
d = json.load(open(sys.argv[1]))
for fr, cups in d.items():
    print("frame", fr)
    for c in cups:
        w = c['rim_r'][0] - c['rim_l'][0]
        print(f"  {c['name']:8s} row {c['row']} w {w:6.1f} rimtop {c['rim_top'][1]:7.1f} arch_top {c['arch_top'][1]:7.1f} arch_bot {max(c['arch_bl'][1], c['arch_br'][1]):7.1f} base {c['base'][1]:7.1f} x {(c['rim_r'][0]+c['rim_l'][0])/2:6.1f}")
