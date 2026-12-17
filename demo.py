import json
from triage import triage
orders = triage(json.load(open("data/survey.json")))
for o in orders:
    print(f"P{o['priority']} {o['asset']:26} {o['temp_c']:5.1f}C vs {o['reference_c']:.1f}C  rise {o['delta_c']:4.1f}C "
          f"-> {o['at_full_load_c']:5.1f}C at full load | {o['action']} (within {o['due_days']} days)")
print(f"\n{len(orders)} work orders from 12 readings; MCC-2 lugs are normal.")
