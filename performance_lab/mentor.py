"""Offline, accessible mentor interface. The avatar is illustrative, not a sensor."""
from html import escape
import json
from .wellness import (EVENTS, FIELDS, RATINGS, PREPARATION, HUNGER_ACTION,
                       LOW_ENERGY_ACTION, LOW_FOCUS_ACTION, DEVICE_PAUSE_ACTION, DEVICE_PAUSE_REASON, DEVICE_EXERCISE_ACTION)

TITLE="Built for your next moment."
VISION=("A personal wellness mentor designed to connect body metrics, habits and how you feel "
        "with your next activity, helping you prepare for everyday life with greater energy, focus and balance.")

MENTOR_STYLE="""
.mentor{background:linear-gradient(120deg,#112b39,#152740);border:1px solid #345064;border-radius:22px;padding:24px}
.mentor-intro{display:flex;gap:18px;align-items:center}.mentor-avatar{width:80px;height:80px;flex:none}
.mentor h2{margin:4px 0;font-size:26px}.mentor .subtle{color:#adc3d1;font-size:14px}
.mentor form{display:grid;grid-template-columns:repeat(auto-fit,minmax(133px,1fr));gap:12px;margin:22px 0}
.mentor label{display:flex;gap:6px;flex-direction:column;font-size:13px;color:#c4d4df}
.mentor select,.mentor input,.mentor button{font:inherit;border:1px solid #4e6576;border-radius:9px;background:#0a1c2c;color:#eef7fa;padding:10px;width:100%;box-sizing:border-box}
.mentor select:focus-visible,.mentor input:focus-visible,.mentor button:focus-visible{outline:3px solid #6be1ce;outline-offset:2px}
.mentor button{background:#70e1c8;color:#102b35;font-weight:bold;cursor:pointer;align-self:end}
.mentor-message{padding:19px;border-radius:14px;background:#0a1d29;border:1px solid #3a5967}
.mentor-message strong{display:block;color:#70e1c8;font-size:19px}
.mentor .evidence{margin-top:18px;padding:10px 0}.mentor .evidence summary{cursor:pointer;font-weight:700}
.mentor .wellness-charts{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px;margin:12px 0}
.mentor .wellness-charts article{padding:14px;border-radius:12px;background:#102334;border:1px solid #345064}
.mentor .wellness-charts svg{display:block;width:100%;height:auto}.mentor table{width:100%;border-collapse:collapse}
.mentor .table-wrap{overflow-x:auto}.mentor th,.mentor td{padding:10px;text-align:left;border-bottom:1px solid #345064;vertical-align:top}
.mentor th{font-size:12px;color:#adc3d1}.mentor .source{font-size:12px;color:#adc3d1}
@media(max-width:560px){.mentor{padding:16px}.mentor-avatar{width:60px;height:60px}.mentor h2{font-size:22px}}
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
      <defs><linearGradient id="mentor-gradient"><stop stop-color="#70e1c8"/><stop offset="1" stop-color="#7f9fdc"/></linearGradient></defs>
      <circle cx="48" cy="48" r="44" fill="#0a1d29" stroke="url(#mentor-gradient)" stroke-width="2"/>
      <path d="M25 59Q48 72 71 59M30 38Q34 29 43 30M53 30Q62 29 66 38" fill="none" stroke="#70e1c8" stroke-width="3" stroke-linecap="round"/>
      <circle cx="35" cy="45" r="3.5" fill="#edf7fb"/><circle cx="61" cy="45" r="3.5" fill="#edf7fb"/>
      <path d="M48 10V18M12 48H20M76 48H84" stroke="#7f9fdc" stroke-width="2" stroke-linecap="round"/>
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
    records=[]
    for f in report["possible_factors"]:
        compare=(f"Median {f['prior_7day_median']:g}; {f['prior_observations']} prior readings; difference {f['difference']:+g}"
                 if "prior_7day_median" in f else "No same-source comparison shown.")
        records.append(f"<tr><td>{escape(f['label'])}</td><td><b>{f['value']:g}</b> {escape(f['unit'])}</td>"
                       f"<td class='source'>{escape(f['source'])} · {escape(f['date'])}</td>"
                       f"<td>{escape(compare)}<div class='source'>{escape(f['interpretation'])}</div></td></tr>")
    graphs=[]
    for key,(_,_,unit,label,_) in FIELDS.items():
        # Preserve source distinction in visualizations. Separate curves per source.
        sources=sorted({day["observations"][key]["source"] for day in report["daily"] if key in day["observations"]})
        for source in sources:
            rows=[{"date":d["date"],key:d["observations"][key]["value"] if key in d["observations"] and d["observations"][key]["source"]==source else None}
                  for d in report["daily"]]
            graphs.append(f'<article><h3>{escape(label)}</h3><p class="source">{escape(source)} · {escape(unit)}</p>'
                          +chart(rows,key,labels={key:label})+"</article>")
    config=json.dumps({"events":PREPARATION,"hunger":HUNGER_ACTION,"lowEnergy":LOW_ENERGY_ACTION,"lowFocus":LOW_FOCUS_ACTION,"higherDevice":bool(report["higher_device_observations"]),"devicePause":DEVICE_PAUSE_ACTION,"deviceReason":DEVICE_PAUSE_REASON,"deviceExercise":DEVICE_EXERCISE_ACTION}).replace("<","\\u003c")
    missing=", ".join(FIELDS[key][3] for key in report["missing_today"]) or "None"
    return f'''<section class="mentor" id="mentor"><div class="mentor-intro">{_avatar()}
    <div><span class="pill">PERFORMANCE MENTOR / EXPERIMENTAL</span><h2>{TITLE}</h2>
    <p class="subtle">{VISION}</p></div></div>
    <p class="subtle">Choose your next activity and tell me how you feel. Ratings are self-reported, not detected. This local preview does not save or transmit your selections.</p>
    <form id="mentor-form">{form}<button type="submit">Prepare for next moment</button></form>
    <div class="mentor-message" aria-live="polite"><strong id="mentor-action">{escape(report["preparation"]["action"])}</strong>
    <p id="mentor-because">{escape(report["preparation"]["because"])}</p><p id="mentor-timing" class="source">{escape(timing)}</p><p id="mentor-state" class="source">Initial self-ratings from the selected date. Changes in this form are temporary session inputs and do not modify the source history below.</p></div>
    <p class="subtle">{escape(report["uncertainty"])}</p>
    <details class="evidence" open><summary>Possible factors and source values · {escape(report["as_of"])}</summary>
    <p class="source">Raw observations are descriptive only. Missing today: {escape(missing)}. {escape(report["method"])}</p>
    <div class="table-wrap"><table><thead><tr><th>Observation</th><th>Source value</th><th>Provenance</th><th>Context / uncertainty</th></tr></thead>
    <tbody>{"".join(records)}</tbody></table></div></details>
    <details class="evidence"><summary>Wellness observation graphs</summary><p class="source">Sources are graphed separately. No missing values are filled. Device stress scores are device-specific.</p>
    <div class="wellness-charts">{"".join(graphs)}</div></details>
    <script>{ROUTE_JS}
    const mentorConfig={config};
    document.getElementById("mentor-form").addEventListener("submit",function(e){{
      e.preventDefault();const data=new FormData(e.currentTarget),state={{}};
      for(const key of ["mood","hunger","focus","energy"]){{if(data.get(key)!=="")state[key]=Number(data.get(key));}}
      const event=data.get("event"), result=nextPreparation(event,state,mentorConfig);
      document.getElementById("mentor-action").textContent=result[0];
      document.getElementById("mentor-because").textContent=result[1];
      document.getElementById("mentor-timing").textContent="Duration: "+(data.get("duration")||"not specified")+" min · Preparation window: "+(data.get("minutes-until")||"not specified")+" min. Supplied timings, not estimates of stamina or focus.";
      document.getElementById("mentor-state").textContent="Session selection: "+event+" · "+Object.entries(state).map(([k,v])=>k+" "+v+"/5").join(", ")+" · Self-reported; not saved.";
    }});
    </script></section>'''


def render_wellness_page(report):
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1"><title>Evolution Performance · Performance Mentor</title>
    <style>body{{margin:0;background:#071321;color:#edf7fb;font:16px system-ui,sans-serif}}
    main{{max-width:1100px;margin:auto;padding:30px}}.pill{{color:#70e1c8;font-size:12px;letter-spacing:1px;font-weight:700}}
    .muted{{color:#adc3d1}}{MENTOR_STYLE}</style></head>
    <body><main><h1>Evolution Performance</h1>{render_mentor(report)}
    <p class="muted">Offline prototype · no live device integration · no medical guidance</p></main></body></html>'''
