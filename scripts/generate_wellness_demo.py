"""Generate purely synthetic context and wellness data. Never reads personal exports."""
import json
from datetime import date, timedelta
from pathlib import Path

root=Path(__file__).resolve().parents[1]
rows=[]
for i in range(9):
    day=date(2026,11,1)+timedelta(days=i)
    obs={}
    values={"sleep_hours":7.2+(i%3)*.3,"activity_minutes":30+(i%4)*5,
            "heart_rate_bpm":62+(i%4),"hrv_ms":51+(i%5),
            "stress_score":32+(i%3)*4}
    if i==8:
        values.update(sleep_hours=6.4,activity_minutes=22,heart_rate_bpm=65,
                      hrv_ms=49,stress_score=46)
    for key,value in values.items():
        if not (key=="hrv_ms" and i==3):
            obs[key]={"value":round(value,1),"source":"synthetic_device"}
    for key,value in {"mood":3 if i==8 else 4,"hunger":4 if i==8 else 2,
                     "energy":2 if i==8 else 4,"focus":3 if i==8 else 4,
                     "water_ml":800+i*50,"meals_logged":2}.items():
        if not (key=="water_ml" and i==2):
            obs[key]={"value":value,"source":"synthetic_self_report"}
    rows.append({"date":day.isoformat(),"observations":obs})
payload={"schema_version":1,"as_of":"2026-11-09","daily":rows,"upcoming":{"kind":"meeting","duration_minutes":45,"minutes_until":10}}
(root/"data"/"wellness_demo.json").write_text(json.dumps(payload,indent=2)+"\n")
print("Synthetic wellness input generated")
