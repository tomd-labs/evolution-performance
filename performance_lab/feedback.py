"""Versioned, local-only activity reflection contract and descriptive validation."""
from datetime import date
from .wellness import EVENTS, SOURCES

VERSION=1
RATING_KEYS=("focus","energy")
STATUSES=("completed","not_completed","not_reported")
CHOICES=("suggestion_used","other_action","no_action","not_reported")
RATING_SOURCES=("session_self_report","synthetic_self_report")
NOTICE="Self-reported changes are descriptive; they do not establish that preparation caused the change."


def _keys(obj,names,label):
    if not isinstance(obj,dict) or set(obj)!=set(names):
        raise ValueError(f"{label}: expected exactly {', '.join(names)}")


def differences(before,after):
    """Return matched after-minus-before rating changes; missing stays null."""
    for name,values in (("before",before),("after",after)):
        _keys(values,RATING_KEYS,name)
        for value in values.values():
            if value is not None and (type(value) is not int or not 1<=value<=5):
                raise ValueError(f"{name}: ratings must be integers 1–5 or null")
    return {key:after[key]-before[key] if before[key] is not None and after[key] is not None else None
            for key in RATING_KEYS}


def validate_feedback(payload):
    """Validate downloaded feedback without silently inventing or correcting values."""
    _keys(payload,("schema_version","records"),"feedback")
    if type(payload["schema_version"]) is not int or payload["schema_version"]!=VERSION:
        raise ValueError("Unsupported feedback schema_version")
    if not isinstance(payload["records"],list):
        raise ValueError("feedback.records must be an array")
    for record in payload["records"]:
        _keys(record,("activity","duration_minutes","minutes_until","before","after","difference",
                      "status","preparation_choice","suggested_action","suggested_reason",
                      "rating_source","context"),"feedback record")
        if record["activity"] not in EVENTS or record["status"] not in STATUSES or record["preparation_choice"] not in CHOICES:
            raise ValueError("Unsupported activity, completion status or preparation choice")
        for key,minimum in (("duration_minutes",1),("minutes_until",0)):
            value=record[key]
            if value is not None and (type(value) is not int or not minimum<=value<=1440):
                raise ValueError(f"{key} must be null or a bounded integer")
        if record["rating_source"] not in RATING_SOURCES:
            raise ValueError("Ratings must have explicit self-report provenance")
        for key in ("suggested_action","suggested_reason"):
            if not isinstance(record[key],str) or not record[key]:
                raise ValueError(f"{key} missing")
        computed=differences(record["before"],record["after"])
        _keys(record["difference"],RATING_KEYS,"difference")
        for key,value in record["difference"].items():
            if (value is not None and type(value) is not int) or value!=computed[key]:
                raise ValueError("difference must match paired self-reports")
        context=record["context"]
        _keys(context,("observation_date","source_categories","higher_device_observations"),"context")
        try:
            if date.fromisoformat(context["observation_date"]).isoformat()!=context["observation_date"]:
                raise ValueError
        except (ValueError,TypeError) as exc:
            raise ValueError("context observation_date must be an ISO date") from exc
        for key,allowed in (("source_categories",SOURCES),("higher_device_observations",("heart_rate_bpm","stress_score"))):
            values=context[key]
            if not isinstance(values,list) or any(value not in allowed for value in values) or len(set(values))!=len(values):
                raise ValueError(f"Invalid context {key}")
    return payload


# Pure helpers included verbatim in the standalone HTML; parity tested with Python.
FEEDBACK_JS="""function pairedChanges(before,after){
  const delta={};
  for(const key of ["focus","energy"]){
    delta[key]=before[key]!==null&&after[key]!==null?after[key]-before[key]:null;
  }
  return delta;
}
function optionalInteger(value,minimum,maximum){
  if(value===null||value===undefined||value==="")return null;
  const n=Number(value);
  if(!Number.isInteger(n)||n<minimum||n>maximum)throw Error("Value out of range");
  return n;
}
function feedbackRecord(snapshot,after,status,preparationChoice){
  return {...snapshot,after:{...after},difference:pairedChanges(snapshot.before,after),status,preparation_choice:preparationChoice};
}
function feedbackExport(records){
  return {schema_version:1,records:records.map(record=>({...record}))};
}"""
