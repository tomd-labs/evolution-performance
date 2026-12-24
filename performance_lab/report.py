"""Standalone, offline HTML report with accessible charts and no third-party scripts."""
from html import escape

LABELS = {"sleep_hours": "Sleep (h)", "hrv_ms": "HRV (ms)", "resting_hr_bpm": "Resting HR (bpm)",
          "training_load": "Training load", "vo2max": "VO₂ max", "ftp_w": "FTP (W)"}


def display(value):
    return "Not available" if value is None else escape(str(value))


def chart(rows, key):
    values = [(i, d[key]) for i, d in enumerate(rows) if d[key] is not None]
    if len(values) < 2:
        return "<p>At least two measurements needed.</p>"
    lo = min(v for _, v in values)
    hi = max(v for _, v in values)
    span = hi - lo or 1
    n = max(1, len(rows) - 1)
    points = " ".join(f"{16 + i/n*328:.1f},{112-(v-lo)/span*92:.1f}" for i,v in values)
    last_value = values[-1][1]
    return f'''<svg viewBox="0 0 360 150" role="img" aria-label="{LABELS[key]} trend from {lo:g} to {hi:g}">
    <path d="M16 20H344 M16 66H344 M16 112H344" stroke="#293d50" stroke-dasharray="4 6"/>
    <polyline fill="none" stroke="#58d8c9" stroke-width="3" stroke-linejoin="round" points="{points}"/>
    <text x="16" y="138" font-size="11" fill="#a6b8ca">{lo:g}–{hi:g}</text>
    <text x="344" y="138" text-anchor="end" font-size="11" fill="#a6b8ca">Latest {last_value:g}</text>
    </svg>'''


def render_html(report):
    rows = report["series"]
    rec = report["recommendation"]
    score = report["readiness"]["score"]
    components = "".join(
        f"<tr><td>{LABELS[c['metric']]}</td><td>{display(c['current'])}</td>"
        f"<td>{display(c['baseline'])}</td><td>{display(c['score'])}</td><td>{c['days']}</td></tr>"
        for c in report["readiness"]["components"]
    )
    cards = "".join(f"<article><h3>{label}</h3>{chart(rows, key)}</article>" for key,label in LABELS.items())
    trend_cards = "".join(
        f"<div><small>{LABELS[key]}</small><strong>{display(info['latest'])}</strong>"
        f"<span>Change %: {display(info['change_pct'])}</span></div>"
        for key, info in report["performance"].items()
    )
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <title>Evolution Performance · Daily report</title>
    <style>body{{margin:0;background:#071321;color:#edf7fb;font:16px system-ui,sans-serif}}
    main{{max-width:1100px;margin:auto;padding:32px}}header{{border-bottom:1px solid #33495b;padding-bottom:16px}}
    h1{{font-size:38px;letter-spacing:-1.4px;margin:8px 0}}small,.muted,span{{color:#a6b8ca}}
    .pill{{color:#58d8c9;font-weight:800;letter-spacing:2px;font-size:12px}}
    .kpis,.charts{{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px}}
    .kpis>div,article,.recommendation{{background:#12243a;border:1px solid #293d50;border-radius:16px;padding:18px}}
    .kpis strong{{display:block;font-size:36px;margin:6px 0;color:#58d8c9}}
    section{{margin:20px 0 30px}}.recommendation h2{{color:#58d8c9}}
    .charts article h3{{margin:0 0 8px}}svg{{display:block;width:100%}}
    table{{width:100%;border-collapse:collapse}}th,td{{border-bottom:1px solid #293d50;padding:10px;text-align:left}}
    footer{{color:#a6b8ca;font-size:13px}}@media(max-width:560px){{main{{padding:16px}}h1{{font-size:27px}}table{{font-size:12px}}}}
    </style></head><body><main><header><span class="pill">EVOLUTION / PERFORMANCE</span><h1>Daily performance report</h1>
    <div class="muted">{escape(report['as_of'])} · {report['record_count']} daily records · Offline analytics</div></header>
    <section class="kpis"><div><small>Readiness heuristic</small><strong>{display(score)}</strong><span>Against personal 14-day baseline</span></div>
    <div><small>Training load ratio</small><strong>{display(report['training_load']['recent_vs_prior_ratio'])}</strong><span>7 days vs prior 28 days</span></div>{trend_cards}</section>
    <section class="recommendation"><span class="pill">TODAY'S ACTION</span><h2>{escape(rec['label'])}</h2>
    <p>{escape(rec['action'])}</p><p class="muted">{escape(rec['reason'])}</p></section>
    <section><h2>Metric trends</h2><div class="charts">{cards}</div></section>
    <section><h2>Why the readiness score?</h2><table><thead><tr><th>Metric</th><th>Latest</th><th>Baseline</th>
    <th>Score</th><th>Baseline days</th></tr></thead><tbody>{components}</tbody></table></section>
    <footer>{escape(report['disclaimer'])} The six charts plot measured data only. For sample runs, all records are synthetic.</footer>
    </main></body></html>"""
