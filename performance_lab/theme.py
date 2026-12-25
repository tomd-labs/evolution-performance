"""Original, accessible design tokens and restrained inline vector icons."""
PALETTE={
    "sleep_hours":"#2563eb","hrv_ms":"#0e7490","heart_rate_bpm":"#b91c1c",
    "resting_hr_bpm":"#b91c1c","activity_minutes":"#15803d","training_load":"#15803d",
    "stress_score":"#a16207","mood":"#0e7490","hunger":"#a16207","focus":"#2563eb",
    "energy":"#15803d","water_ml":"#0e7490","meals_logged":"#a16207",
    "vo2max":"#0e7490","ftp_w":"#15803d","readiness":"#2563eb","load_ratio":"#15803d",
}

# All shapes are original, generic pictograms. Color denotes metric family,
# not a clinical or wellness status.
_PATHS={
    "sleep_hours":'<path d="M16 3a8.5 8.5 0 1 0 5 14 9 9 0 0 1-5-14Z"/><path d="M18 6v4m-2-2h4"/>',
    "hrv_ms":'<path d="M2 12h5l3-6 4 12 3-6h5"/>',
    "heart_rate_bpm":'<path d="M12 20S4 15 4 9a4 4 0 0 1 8-1 4 4 0 0 1 8 1c0 6-8 11-8 11Z"/>',
    "activity_minutes":'<path d="M4 18h16M6 15l4-7 4 4 4-8"/><path d="M16 4h2v2"/>',
    "stress_score":'<path d="M4 16a8 8 0 1 1 16 0M12 14l4-5M3 17h18"/><circle cx="12" cy="14" r="1.5"/>',
    "mood":'<circle cx="12" cy="12" r="9"/><path d="M8 14q4 4 8 0M8 9h.1M16 9h.1"/>',
    "hunger":'<path d="M4 3v7q0 3 3 3v8M7 3v7M10 3v7q0 3-3 3M18 3q-4 4-4 10h4v8M18 3v10"/>',
    "focus":'<path d="M20 9V4h-5M4 9V4h5M4 15v5h5M20 15v5h-5"/><circle cx="12" cy="12" r="3"/>',
    "energy":'<path d="M13 2 5 14h6l-1 8 9-13h-6l1-7Z"/>',
    "water_ml":'<path d="M12 3c-3 4-6 8-6 12a6 6 0 0 0 12 0c0-4-3-8-6-12Z"/><path d="M9 16q1 3 3 3"/>',
    "training_load":'<path d="M5 8v8M19 8v8M8 6v12M16 6v12M8 12h8M3 12h2M19 12h2"/>',
    "vo2max":'<path d="M12 4v9M10 7C5 6 4 13 4 17c0 3 5 2 6 0V7Zm4 0c5-1 6 6 6 10 0 3-5 2-6 0V7Z"/>',
    "ftp_w":'<path d="M13 2 5 14h6l-1 8 9-13h-6l1-7Z"/>',
    "readiness":'<path d="M4 16a8 8 0 1 1 16 0M12 14l4-5M3 17h18"/>',
}


def accent(key):
    return PALETTE.get(key,"#2563eb")


def icon(key):
    aliases={"resting_hr_bpm":"heart_rate_bpm","meals_logged":"hunger","load_ratio":"training_load"}
    shape=_PATHS.get(aliases.get(key,key),_PATHS["activity_minutes"])
    return (f'<svg class="metric-icon" viewBox="0 0 24 24" aria-hidden="true" fill="none" '
            f'stroke="{accent(key)}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{shape}</svg>')


def evolution_mark():
    return '''<svg class="evolution-mark" viewBox="0 0 40 40" role="img" aria-label="Evolution Performance mark">
      <rect x="1" y="1" width="38" height="38" rx="12" fill="#ffffff" stroke="#d9e3ed"/>
      <path d="M9 27V14l9 7 5-7 8 5" fill="none" stroke="#2563eb" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>
      <circle cx="31" cy="19" r="3" fill="#15803d"/><path d="M9 31h13" stroke="#0e7490" stroke-width="2.8" stroke-linecap="round"/>
    </svg>'''


BASE_STYLE="""
:root{color-scheme:light;--surface:#fff;--ink:#142234;--muted:#526579;--line:#dbe4ee;--accent:#2563eb;--bg:#f3f6fa}
*,*::before,*::after{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Arial,sans-serif}
main{max-width:1180px;margin:auto;padding:32px 28px}
h1,h2,h3{line-height:1.22;letter-spacing:-.025em;margin:0 0 9px}
h1{font-size:38px;letter-spacing:-1.5px}h2{font-size:27px}h3{font-size:18px}
p{margin:7px 0 14px}small,.muted,.source,.subtle{color:var(--muted)}
.pill{color:#1d4ed8;font-weight:750;letter-spacing:1.5px;font-size:11px}
.evolution-mark{width:40px;height:40px;flex:none}.brand-row{display:flex;align-items:center;gap:10px;margin-bottom:14px}
.metric-icon{width:24px;height:24px;flex:none;display:inline-block;vertical-align:middle}
.metric-heading{display:flex;gap:9px;align-items:center}
header{padding:24px 0 10px;margin-bottom:14px}
section{margin:20px 0 26px}
article{min-width:0}
.kpis,.charts{display:grid;grid-template-columns:repeat(auto-fit,minmax(215px,1fr));gap:12px}
.kpis>div,.charts>article,.recommendation,.period-panel{background:var(--surface);border:1px solid var(--line);border-radius:18px;padding:18px}
.kpis strong{display:block;font-size:34px;line-height:1.25;margin:7px 0;color:#1d4ed8}
.charts article h3{margin-bottom:8px}.charts svg:not(.metric-icon){display:block;width:100%}
.tiny{font-size:12px}.table-wrap{overflow-x:auto}
table{width:100%;border-collapse:collapse}
th,td{border-bottom:1px solid var(--line);padding:12px 10px;text-align:left;vertical-align:top}
thead th{font-size:12px;text-transform:uppercase;letter-spacing:.45px;color:var(--muted)}
.period-panel{margin:12px 0}
summary{cursor:pointer;padding:3px 0;display:flex;gap:10px;align-items:center}
summary:before{content:'＋';color:#1d4ed8;font-weight:750}details[open]>summary:before{content:'−'}
summary span{margin-left:auto;font-size:13px;color:var(--muted)}
summary:focus-visible,a:focus-visible{outline:3px solid #2563eb;outline-offset:3px;border-radius:4px}
.cell-note,.badge{display:block;font-size:12px;color:var(--muted)}
.badge{color:#854d0e;font-weight:650;margin-top:5px;letter-spacing:.45px}
.coverage{width:68px;height:7px;background:#e6edf5;border-radius:8px;margin:3px 0 7px;overflow:hidden}
.coverage>div{height:100%;background:#0e7490}
footer{color:var(--muted);font-size:13px;margin-top:22px}
@media(max-width:560px){main{padding:14px}header{padding-top:16px}h1{font-size:29px}h2{font-size:23px}table{font-size:13px}.brand-row{margin-bottom:8px}.kpis,.charts{grid-template-columns:minmax(0,1fr)}summary span{display:none}}
"""
