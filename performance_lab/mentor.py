"""Offline, accessible mentor interface. The avatar is illustrative, not a sensor."""
from html import escape
import json
from .feedback import FEEDBACK_JS, NOTICE
from .theme import BASE_STYLE, accent, icon, evolution_mark
from .wellness import (EVENTS, FIELDS, RATINGS, PREPARATION, HUNGER_ACTION,
                       LOW_ENERGY_ACTION, LOW_FOCUS_ACTION, DEVICE_PAUSE_ACTION, DEVICE_PAUSE_REASON, DEVICE_EXERCISE_ACTION)

TITLE="Built for your next moment."
VISION=("A personal wellness mentor designed to connect body metrics, habits and how you feel "
        "with your next activity, helping you prepare for everyday life with greater energy, focus and balance.")

MENTOR_STYLE="""
.mentor{background:var(--surface);border:1px solid var(--line);border-radius:25px;padding:26px;box-shadow:0 10px 40px #203d5c0a}
.mentor-intro{display:flex;gap:18px;align-items:center}.mentor-avatar{width:72px;height:72px;flex:none}
.mentor h2{margin:4px 0;font-size:27px}.mentor .subtle{font-size:14px}
.mentor form{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:12px;margin:20px 0}
.mentor label{display:flex;gap:6px;flex-direction:column;font-size:13px;font-weight:600;color:#45576b}
.mentor select,.mentor input,.mentor button{font:inherit;border:1px solid #cbd7e3;border-radius:11px;background:#fff;color:#142234;padding:12px;width:100%;min-width:0}
.mentor select:focus-visible,.mentor input:focus-visible,.mentor button:focus-visible{outline:3px solid #2563eb;outline-offset:2px}
.mentor button{background:#1d4ed8;color:#fff;border-color:transparent;font-weight:700;cursor:pointer;align-self:end}
.mentor-message{padding:20px;border-radius:16px;background:#eef5ff;border:1px solid #d6e7ff}
.mentor-message strong{display:block;color:#1d4ed8;font-size:20px;line-height:1.35}
.mentor-glance{display:grid;grid-template-columns:repeat(auto-fit,minmax(135px,1fr));gap:10px;margin:20px 0}
.mentor-glance article{background:#f7f9fc;border:1px solid var(--line);padding:14px;border-radius:16px;min-width:0}
.mentor-glance .glance-value{display:block;font-size:27px;font-weight:750;color:var(--metric-accent);line-height:1.3;margin:6px 0}
.mentor-glance .glance-label{font-size:13px;color:#45576b;font-weight:650;display:flex;align-items:center;gap:7px}
.mentor-reflection{border:1px solid var(--line);background:#fbfcfe;border-radius:18px;padding:20px;margin:20px 0}
.mentor-reflection h3{margin-top:0}.mentor-reflection fieldset{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));border:0;padding:0;gap:10px;min-width:0;width:100%}
.mentor-reflection form{display:block;margin:12px 0}.mentor .secondary{background:#fff;color:#1d4ed8;border:1px solid #b7cef6}
.mentor button:disabled{opacity:.5;cursor:not-allowed}.mentor .session-actions{display:flex;gap:10px}.mentor .session-actions button{width:auto;flex:1}
.mentor-reflection .reflection-result{padding:14px;border-radius:12px;background:#f0f6fc;margin:12px 0;overflow-wrap:anywhere}
.mentor-reflection table{font-size:14px}
.mentor .evidence{margin-top:22px;padding:10px 0}.mentor .evidence summary{cursor:pointer;font-weight:700}
.mentor .wellness-charts{display:grid;grid-template-columns:repeat(auto-fit,minmax(215px,1fr));gap:12px;margin:14px 0}
.mentor .wellness-charts article{padding:15px;border-radius:15px;background:#f7f9fc;border:1px solid var(--line);min-width:0}
.mentor .wellness-charts svg:not(.metric-icon){display:block;width:100%;height:auto}.mentor table{width:100%;border-collapse:collapse}
.mentor .table-wrap{overflow-x:auto}.mentor th,.mentor td{padding:10px;text-align:left;border-bottom:1px solid var(--line);vertical-align:top}
.mentor th{font-size:12px;color:var(--muted)}.mentor .source{font-size:12px;color:var(--muted)}
@media(max-width:560px){.mentor{padding:16px}.mentor-avatar{width:52px;height:52px}.mentor h2{font-size:22px}.mentor-glance{grid-template-columns:repeat(2,minmax(0,1fr))}.mentor-glance article{padding:11px}.mentor-glance .glance-value{font-size:23px}.mentor form{grid-template-columns:repeat(2,minmax(0,1fr));gap:9px}.mentor select,.mentor input,.mentor button{min-height:44px;padding:9px}.mentor-intro{gap:10px}.mentor .wellness-charts{grid-template-columns:minmax(0,1fr)}.mentor-reflection{padding:14px}.mentor-reflection fieldset{grid-template-columns:repeat(2,minmax(0,1fr))}.mentor .session-actions{flex-direction:column}}
@media(max-width:350px){.mentor form,.mentor-reflection fieldset{grid-template-columns:1fr}}
"""

# The same declared preparation text is shared with Python; the compact route is
# checked against representative Python outcomes in tests.
ROUTE_JS="""function nextPreparation(event,state,config){
 if(event!=="meal" && (state.hunger||0)>=4)return [config.hunger,"Hunger was rated 4 or 5 out of 5."];
 if((state.energy||3)<=2)return [config.lowEnergy,"Energy was rated 1 or 2 out of 5."];
 if(["meeting","reading"].includes(event)&&(state.focus||3)<=2)return [config.lowFocus,"Focus was rated 1 or 2 out of 5."];
 if(event==="exercise"&&config.higherDevice)return [config.deviceExercise,config.deviceReason];
 if(["meeting","reading","social"].includes(event)&&config.higherDevice)return [config.devicePause,config.deviceReason];
 return [config.events[event],"This is a general preparation idea for the selected activity, not an inference about your health."];
}"""


def _select(name,label,options,selected):
    return (f'<label>{escape(label)}<select name="{escape(name)}">'+
            "".join(f'<option value="{escape(str(value))}"{" selected" if value==selected else ""}>'
                    f'{escape(str(text))}</option>' for value,text in options)+
            '</select></label>')


def _avatar():
    return '''<svg class="mentor-avatar" viewBox="0 0 96 96" role="img" aria-label="Illustrative Performance Mentor avatar">
      <defs><linearGradient id="mentor-gradient"><stop stop-color="#0e7490"/><stop offset="1" stop-color="#2563eb"/></linearGradient></defs>
      <circle cx="48" cy="48" r="44" fill="#eef5ff" stroke="url(#mentor-gradient)" stroke-width="2"/>
      <path d="M25 59Q48 72 71 59M30 38Q34 29 43 30M53 30Q62 29 66 38" fill="none" stroke="#0e7490" stroke-width="3" stroke-linecap="round"/>
      <circle cx="35" cy="45" r="3.5" fill="#142234"/><circle cx="61" cy="45" r="3.5" fill="#142234"/>
      <path d="M48 10V18M12 48H20M76 48H84" stroke="#2563eb" stroke-width="2" stroke-linecap="round"/>
    </svg>'''


def render_mentor(report):
    from .report import chart
    options=[("", "Not reported")]+[(i,str(i)) for i in range(1,6)]
    form=_select("event","Next activity",[(event,event.title()) for event in EVENTS],report["upcoming"]["kind"])
    for key,label in [("mood","Mood (1 low · 5 high)"),("hunger","Hunger (1 low · 5 high)"),
                      ("focus","Focus (1 low · 5 high)"),("energy","Energy (1 low · 5 high)")]:
        form+=_select(key,label,options,report["reported_state"].get(key,""))
    duration=report["upcoming"].get("duration_minutes","")
    minutes_until=report["upcoming"].get("minutes_until","")
    form+=f'<label>Event duration (min, optional)<input name="duration" type="number" min="1" max="1440" value="{duration}"></label>'
    form+=f'<label>Minutes until event (optional)<input name="minutes-until" type="number" min="0" max="1440" value="{minutes_until}"></label>'
    timing=f"Duration: {duration if duration != '' else 'not specified'} min · Preparation window: {minutes_until if minutes_until != '' else 'not specified'} min. These are supplied timings, not estimates of stamina or focus."
    reflection_form=(
        _select("status","Activity outcome",[("not_reported","Not reported"),("completed","Completed"),("not_completed","Not completed")],"not_reported")
        +_select("choice","Preparation used",[("not_reported","Not reported"),("suggestion_used","Used suggested action"),("other_action","Another action"),("no_action","No preparation")],"not_reported")
        +_select("after-focus","Focus after (1–5)",options,"")
        +_select("after-energy","Energy after (1–5)",options,"")
    )
    glance=[]
    factors={f["metric"]:f for f in report["possible_factors"]}
    for key in ("sleep_hours","energy","focus","stress_score"):
        if key in factors:
            f=factors[key]
            value=f'{f["value"]:g}'
            if key=="sleep_hours": value+=" h"
            elif key in ("energy","focus"): value+="/5"
            detail=f'{escape(f["source"])} · {escape(f["date"])}'
            if key=="stress_score": detail+=" · device-specific 0–100"
            if "difference" in f:
                detail+=f' · Δ {f["difference"]:+g} vs recent median'
        else:
            value="Not reported"; detail="No observation for this date"
        glance.append(f'<article style="--metric-accent:{accent(key)}"><span class="glance-label">{icon(key)}{escape(FIELDS[key][3])}</span><b class="glance-value">{value}</b><span class="source">{detail}</span></article>')
    records=[]
    for f in report["possible_factors"]:
        compare=(f"Median {f['prior_7day_median']:g}; {f['prior_observations']} prior readings; difference {f['difference']:+g}"
                 if "prior_7day_median" in f else "No same-source comparison shown.")
        records.append(f"<tr><td>{escape(f['label'])}</td><td><b>{f['value']:g}</b> {escape(f['unit'])}</td>"
                       f"<td class='source'>{escape(f['source'])} · {escape(f['date'])}</td>"
                       f"<td>{escape(compare)}<div class='source'>{escape(f['interpretation'])}</div></td></tr>")
    graphs=[]; secondary_graphs=[]
    for key,(_,_,unit,label,_) in FIELDS.items():
        # Preserve source distinction in visualizations. Separate curves per source.
        sources=sorted({day["observations"][key]["source"] for day in report["daily"] if key in day["observations"]})
        for source in sources:
            rows=[{"date":d["date"],key:d["observations"][key]["value"] if key in d["observations"] and d["observations"][key]["source"]==source else None}
                  for d in report["daily"]]
            target=graphs if key in ('sleep_hours','hrv_ms','stress_score') else secondary_graphs
            target.append(f'<article><h3 class="metric-heading">{icon(key)}{escape(label)}</h3><p class="source">{escape(source)} · {escape(unit)}</p>'
                          +chart(rows,key,labels={key:label})+"</article>")
    config=json.dumps({"events":PREPARATION,"hunger":HUNGER_ACTION,"lowEnergy":LOW_ENERGY_ACTION,"lowFocus":LOW_FOCUS_ACTION,"higherDevice":bool(report["higher_device_observations"]),"devicePause":DEVICE_PAUSE_ACTION,"deviceReason":DEVICE_PAUSE_REASON,"deviceExercise":DEVICE_EXERCISE_ACTION}).replace("<","\\u003c")
    context=json.dumps({"observation_date":report["as_of"],"source_categories":sorted({f["source"] for f in report["possible_factors"]}),"higher_device_observations":report["higher_device_observations"]}).replace("<","\\u003c")
    missing=", ".join(FIELDS[key][3] for key in report["missing_today"]) or "None"
    return f'''<section class="mentor" id="mentor"><div class="mentor-intro">{_avatar()}
    <div><span class="pill">PERFORMANCE MENTOR / EXPERIMENTAL</span><h2>{TITLE}</h2>
    <p class="subtle">{VISION}</p></div></div>
    <div class="mentor-glance" aria-label="Wellness at a glance">{"".join(glance)}</div>
    <p class="subtle">Choose your next activity and tell me how you feel. Ratings are self-reported, not detected. This local preview does not save or transmit your selections.</p>
    <form id="mentor-form">{form}<button type="submit">Prepare for next moment</button></form>
    <div class="mentor-message" aria-live="polite"><strong id="mentor-action">{escape(report["preparation"]["action"])}</strong>
    <p id="mentor-because">{escape(report["preparation"]["because"])}</p><p id="mentor-timing" class="source">{escape(timing)}</p><p id="mentor-state" class="source">Initial self-ratings from the selected date. Changes in this form are temporary session inputs and do not modify the source history below.</p></div>
    <section class="mentor-reflection" aria-labelledby="reflection-heading">
      <h3 id="reflection-heading">Reflect after your next moment</h3>
      <p class="source">Optional. Choose Prepare above to capture your confirmed before-ratings and suggested action. Then return here after the activity. Nothing is stored outside this page unless you explicitly download JSON.</p>
      <p class="source" id="reflection-pending" aria-live="polite">No activity prepared yet.</p>
      <form id="feedback-form"><fieldset id="feedback-fields" disabled><legend class="source">After activity</legend>{reflection_form}
      <button type="submit">Record reflection</button></fieldset></form>
      <div id="feedback-result" class="reflection-result" aria-live="polite">No session reflections recorded.</div>
      <div class="session-actions"><button id="feedback-export" class="secondary" type="button" disabled>Download session JSON</button>
      <button id="feedback-clear" class="secondary" type="button">Clear session reflections</button></div>
      <p class="source">{escape(NOTICE)} A downloaded file remains on your device until you delete it; the app cannot delete it. The original observations are unchanged.</p>
    </section>
    <p class="subtle">{escape(report["uncertainty"])}</p>
    <details class="evidence" open><summary>Wellness observation graphs</summary><p class="source">Sources are graphed separately. No missing values are filled. Device stress scores are device-specific.</p>
    <div class="wellness-charts">{"".join(graphs)}</div>
    <details><summary>More observation graphs</summary><div class="wellness-charts">{"".join(secondary_graphs)}</div></details></details>
    <details class="evidence"><summary>Possible factors and source values · {escape(report["as_of"])}</summary>
    <p class="source">Raw observations are descriptive only. Missing today: {escape(missing)}. {escape(report["method"])}</p>
    <div class="table-wrap"><table><thead><tr><th>Observation</th><th>Source value</th><th>Provenance</th><th>Context / uncertainty</th></tr></thead>
    <tbody>{"".join(records)}</tbody></table></div></details>
    <script>{ROUTE_JS}
    {FEEDBACK_JS}
    const mentorConfig={config},contextProvenance={context};
    const sessionRecords=[];
    let pendingFeedback=null;
    const feedbackForm=document.getElementById("feedback-form");
    const feedbackFields=document.getElementById("feedback-fields");
    const feedbackResult=document.getElementById("feedback-result");
    const pendingLabel=document.getElementById("reflection-pending");
    const exportButton=document.getElementById("feedback-export");
    const clearButton=document.getElementById("feedback-clear");
    document.getElementById("mentor-form").addEventListener("submit",function(e){{
      e.preventDefault();const data=new FormData(e.currentTarget),state={{}};
      for(const key of ["mood","hunger","focus","energy"]){{if(data.get(key)!=="")state[key]=Number(data.get(key));}}
      const event=data.get("event"), result=nextPreparation(event,state,mentorConfig);
      document.getElementById("mentor-action").textContent=result[0];
      document.getElementById("mentor-because").textContent=result[1];
      document.getElementById("mentor-timing").textContent="Duration: "+(data.get("duration")||"not specified")+" min · Preparation window: "+(data.get("minutes-until")||"not specified")+" min. Supplied timings, not estimates of stamina or focus.";
      const duration=optionalInteger(data.get("duration"),1,1440),minutesUntil=optionalInteger(data.get("minutes-until"),0,1440);
      pendingFeedback={{activity:event,duration_minutes:duration,minutes_until:minutesUntil,before:{{focus:state.focus??null,energy:state.energy??null}},
        suggested_action:result[0],suggested_reason:result[1],rating_source:"session_self_report",context:contextProvenance}};
      feedbackForm.reset();feedbackFields.disabled=false;
      pendingLabel.textContent="Ready to reflect after "+event+" · before focus "+(state.focus??"not reported")+" · before energy "+(state.energy??"not reported")+". A new Prepare selection replaces this pending activity only.";
      document.getElementById("mentor-state").textContent="Session selection: "+event+" · "+Object.entries(state).map(([k,v])=>k+" "+v+"/5").join(", ")+" · Self-reported; not saved.";
    }});
    feedbackForm.addEventListener("submit",function(e){{
      e.preventDefault();
      if(!pendingFeedback)return;
      const data=new FormData(e.currentTarget);
      const after={{focus:optionalInteger(data.get("after-focus"),1,5),energy:optionalInteger(data.get("after-energy"),1,5)}};
      const status=data.get("status"),choice=data.get("choice");
      if(after.focus===null&&after.energy===null&&status==="not_reported"&&choice==="not_reported"){{
        feedbackResult.textContent="Choose at least one reflection field, or skip this optional step.";return;
      }}
      const record=feedbackRecord(pendingFeedback,after,status,choice);sessionRecords.push(record);
      const label={{focus:"Focus",energy:"Energy"}};
      feedbackResult.textContent="Session reflections: "+sessionRecords.length+" · "+record.activity+" · "+record.status.replaceAll("_"," ")+" · Preparation: "+record.preparation_choice.replaceAll("_"," ")+
        " · "+Object.keys(label).map(k=>label[k]+": "+(record.before[k]??"not reported")+" → "+(record.after[k]??"not reported")+
          (record.difference[k]===null?" (no paired change)":" (Δ "+(record.difference[k]>0?"+":"")+record.difference[k]+")")).join(" · ")+
        ". Self-reported changes only; not an effect estimate.";
      pendingFeedback=null;feedbackFields.disabled=true;pendingLabel.textContent="Reflection recorded in this browser session only.";
      exportButton.disabled=false;
    }});
    exportButton.addEventListener("click",function(){{
      if(!sessionRecords.length)return;
      const blob=new Blob([JSON.stringify(feedbackExport(sessionRecords),null,2)+"\\n"],{{type:"application/json"}});
      const url=URL.createObjectURL(blob),link=document.createElement("a");link.href=url;
      link.download="evolution-performance-feedback-v1.json";link.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
    }});
    clearButton.addEventListener("click",function(){{
      sessionRecords.length=0;pendingFeedback=null;feedbackForm.reset();feedbackFields.disabled=true;exportButton.disabled=true;
      feedbackResult.textContent="Session reflections cleared. Any previously downloaded JSON files remain on your device.";
      pendingLabel.textContent="No activity prepared yet.";
    }});
    </script></section>'''


def render_wellness_page(report):
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1"><title>Evolution Performance · Performance Mentor</title>
    <style>{BASE_STYLE}{MENTOR_STYLE}</style></head>
    <body><main><header><div class="brand-row">{evolution_mark()}<span class="pill">EVOLUTION / PERFORMANCE</span></div><h1>Evolution Performance</h1></header>{render_mentor(report)}
    <p class="muted">Offline prototype · no live device integration · no medical guidance</p></main></body></html>'''
