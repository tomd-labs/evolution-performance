"""Local, source-aware everyday wellness context and conservative preparation ideas."""
from datetime import date
from statistics import median
from pathlib import Path
import json
import math

SCHEMA_VERSION = 1
EVENTS = ("meeting", "reading", "social", "meal", "exercise")
# Values are descriptive, not clinical ranges or recommended targets.
FIELDS = {
    "sleep_hours": (0,24,"h","Sleep duration","measurement"),
    "activity_minutes": (0,1440,"min","Activity recorded","measurement"),
    "heart_rate_bpm": (20,250,"bpm","Heart rate (recorded value)","measurement"),
    "hrv_ms": (1,300,"ms","Heart-rate variability","measurement"),
    "stress_score": (0,100,"device-specific 0–100","Device stress score","measurement"),
    "mood": (1,5,"self-rating 1–5","Mood","self_report"),
    "hunger": (1,5,"self-rating 1–5","Hunger","self_report"),
    "focus": (1,5,"self-rating 1–5","Focus","self_report"),
    "energy": (1,5,"self-rating 1–5","Energy","self_report"),
    "water_ml": (0,20000,"mL logged","Water logged","self_report"),
    "meals_logged": (0,30,"meals logged","Meals logged","self_report"),
}
RATINGS = ("mood","hunger","focus","energy")
SOURCES = ("device_export","manual_entry","self_report","synthetic_device","synthetic_self_report")
PREPARATION = {
    "meeting": "Take two quiet minutes before the meeting to note the one outcome you want.",
    "reading": "Choose a short, distraction-free reading interval and a comfortable place to begin.",
    "social": "Give yourself a little transition time and decide on one easy way to engage.",
    "meal": "Pause before eating and choose a familiar meal that suits your preferences and usual needs.",
    "exercise": "Begin with a comfortable familiar warm-up and reassess how you feel before adding intensity.",
}
# One priority-based preparation rule, not a causal model or individualized prescription.
HUNGER_ACTION = "If it suits you and your usual eating plan, consider a familiar snack or meal before starting."
LOW_ENERGY_ACTION = "Take a brief quiet break before the activity and start with a smaller, manageable step."
LOW_FOCUS_ACTION = "Write down one next step and set aside one distraction before you begin."
DEVICE_PAUSE_ACTION = "If time permits, take a brief calm pause and settle in before the activity."
DEVICE_EXERCISE_ACTION = "Pause before deciding whether to proceed. Do not use this device difference alone to set exercise intensity."
DEVICE_PAUSE_REASON = "A recorded device stress score or heart-rate value is above the recent same-source-category median. This is descriptive, not a diagnosis or an inference about your feelings."


def _strict_keys(value, allowed, required, label):
    if not isinstance(value, dict):
        raise ValueError(f"{label} must be an object")
    missing = set(required)-value.keys()
    extra = value.keys()-set(allowed)
    if missing or extra:
        raise ValueError(f"{label}: missing {sorted(missing)}; unsupported {sorted(extra)}")


def validate_payload(payload):
    _strict_keys(payload,("schema_version","as_of","daily","upcoming"),("schema_version","as_of","daily","upcoming"),"wellness")
    if type(payload["schema_version"]) is not int or payload["schema_version"] != SCHEMA_VERSION:
        raise ValueError("Unsupported wellness schema_version")
    try:
        as_of=date.fromisoformat(payload["as_of"])
    except (TypeError,ValueError) as exc:
        raise ValueError("as_of must be an ISO calendar date") from exc
    if as_of.isoformat()!=payload["as_of"]:
        raise ValueError("as_of must use YYYY-MM-DD")
    if not isinstance(payload["daily"],list) or not payload["daily"]:
        raise ValueError("daily must be a non-empty array")
    seen=set()
    for d in payload["daily"]:
        _strict_keys(d,("date","observations"),("date","observations"),"daily item")
        try:
            stamp=date.fromisoformat(d["date"])
        except (TypeError,ValueError) as exc:
            raise ValueError("daily.date must be an ISO calendar date") from exc
        if stamp.isoformat()!=d["date"]:
            raise ValueError("daily.date must use YYYY-MM-DD")
        if stamp in seen or stamp>as_of:
            raise ValueError("Duplicate or future observation date")
        seen.add(stamp)
        _strict_keys(d["observations"],FIELDS,(),"observations")
        for key, observation in d["observations"].items():
            _strict_keys(observation,("value","source"),("value","source"),key)
            value,source=observation["value"],observation["source"]
            low,high,_,_,kind=FIELDS[key]
            if type(value) not in (int,float) or not math.isfinite(value) or not low<=value<=high:
                raise ValueError(f"{key}: expected finite value {low}..{high}")
            if key in RATINGS and type(value) is not int:
                raise ValueError(f"{key}: expected an integer self-rating")
            if source not in SOURCES:
                raise ValueError(f"{key}: unsupported source")
            if kind=="self_report" and source not in ("self_report","synthetic_self_report"):
                raise ValueError(f"{key}: must be explicitly self-reported")
    upcoming=payload["upcoming"]
    _strict_keys(upcoming,("kind","duration_minutes","minutes_until"),("kind",),"upcoming")
    if upcoming["kind"] not in EVENTS:
        raise ValueError("Unsupported upcoming.kind")
    for key,minimum in (("duration_minutes",1),("minutes_until",0)):
        if key in upcoming and (type(upcoming[key]) is not int or not minimum<=upcoming[key]<=1440):
            raise ValueError(f"upcoming.{key} must be an integer {minimum}..1440")
    return payload


def read_wellness(path):
    return validate_payload(json.loads(Path(path).read_text(encoding="utf-8")))


def preparation(event, state, higher_device_observation=False):
    """State is user-selected ratings; omitted ratings remain unknown."""
    if event not in EVENTS:
        raise ValueError("Unsupported event")
    for key,value in state.items():
        if key not in RATINGS or type(value) is not int or not 1<=value<=5:
            raise ValueError(f"Invalid self-rated {key}")
    if event!="meal" and state.get("hunger",0)>=4:
        return {"action":HUNGER_ACTION,"because":"Hunger was rated 4 or 5 out of 5."}
    if state.get("energy",3)<=2:
        return {"action":LOW_ENERGY_ACTION,"because":"Energy was rated 1 or 2 out of 5."}
    if event in ("meeting","reading") and state.get("focus",3)<=2:
        return {"action":LOW_FOCUS_ACTION,"because":"Focus was rated 1 or 2 out of 5."}
    if event=="exercise" and higher_device_observation:
        return {"action":DEVICE_EXERCISE_ACTION,"because":DEVICE_PAUSE_REASON}
    if event in ("meeting","social","reading") and higher_device_observation:
        return {"action":DEVICE_PAUSE_ACTION,"because":DEVICE_PAUSE_REASON}
    return {"action":PREPARATION[event],
            "because":"This is a general preparation idea for the selected activity, not an inference about your health."}


def evaluate_wellness(payload):
    validate_payload(payload)
    daily=sorted(payload["daily"],key=lambda d:d["date"])
    current=next((d["observations"] for d in daily if d["date"]==payload["as_of"]),{})
    state={key:current[key]["value"] for key in RATINGS if key in current}
    factors=[]
    for key,(low,high,unit,label,kind) in FIELDS.items():
        if key not in current:
            continue
        entry=current[key]
        factor={"metric":key,"label":label,"value":entry["value"],"unit":unit,"source":entry["source"],
                "date":payload["as_of"],"interpretation":"Recorded observation only; it may or may not relate to how you feel."}
        # Compare recent values from the SAME source label and metric, no imputation or pooling.
        prior=[d["observations"][key]["value"] for d in daily if
               1 <= (date.fromisoformat(payload["as_of"])-date.fromisoformat(d["date"])).days <= 7
               and key in d["observations"] and d["observations"][key]["source"]==entry["source"]]
        if kind=="measurement" and len(prior)>=3:
            baseline=median(prior)
            delta=entry["value"]-baseline
            factor.update(prior_7day_median=baseline,prior_observations=len(prior),
                          difference=round(delta,2),above_recent_median=delta>0,
                          interpretation="Compared with recent same-source observations; this does not establish a cause or a clinical threshold.")
        if kind=="self_report":
            factor["interpretation"]="Explicit self-report; not inferred from heart rate, HRV or another signal."
        factors.append(factor)
    higher=[f["metric"] for f in factors if f["metric"] in ("stress_score","heart_rate_bpm") and f["source"] in ("device_export","synthetic_device") and f.get("above_recent_median")]
    return {"schema_version":SCHEMA_VERSION,"as_of":payload["as_of"],"daily":daily,
            "upcoming":payload["upcoming"],"reported_state":state,"possible_factors":factors,
            "missing_today":[key for key in FIELDS if key not in current],
            "higher_device_observations":higher,
            "preparation":preparation(payload["upcoming"]["kind"],state,bool(higher)),
            "uncertainty":"These observations may be related or unrelated. This rule-based prototype cannot infer emotions, diagnose conditions, establish causation, or predict how you will perform.",
            "method":"Use today's explicit self-ratings for one conservative suggestion. If no higher-priority self-report rule applies, above-median device stress or heart rate can motivate a calm preparation pause for meeting, reading or social activity. Comparisons are descriptive only; no missing readings are imputed. Duration and time until the event are optional user inputs, not predictions."}
