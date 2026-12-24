"""Responsive, offline HTML analysis with accessible calendars and no web dependencies."""
from datetime import date
from html import escape

LABELS = {"sleep_hours": "Sleep (h)", "hrv_ms": "HRV (ms)", "resting_hr_bpm": "Resting HR (bpm)",
          "training_load": "Training load", "vo2max": "VO₂ max", "ftp_w": "FTP (W)"}
PERIOD_LABELS = {"week": "Weekly", "month": "Monthly", "year": "Yearly"}


def display(value):
    return "—" if value is None else escape(str(value))


def chart(rows, key, labels=LABELS):
    """Position points by calendar-day offset, breaking lines across absent dates."""
    if not rows:
        return "<p>No measurements available.</p>"
    first = date.fromisoformat(rows[0]["date"])
    values = [(date.fromisoformat(d["date"]), d[key]) for d in rows if d[key] is not None]
    if not values:
        return "<p>No measurements available.</p>"
    lo, hi = min(v for _, v in values), max(v for _, v in values)
    span = hi - lo
    total = max(1, (date.fromisoformat(rows[-1]["date"]) - first).days)
    def pos(day, value):
        return (16 + (day-first).days / total*328, 66 if not span else 112 - (value-lo)/span*92)
    points = [pos(day, val) for day,val in values]
    segments = []
    for i in range(1, len(points)):
        if (values[i][0] - values[i-1][0]).days == 1:
            x1,y1 = points[i-1]
            x2,y2 = points[i]
            segments.append(f'<path d="M{x1:.1f},{y1:.1f}L{x2:.1f},{y2:.1f}"/>')
    dots = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2"><title>{escape(day.isoformat())}: {val:g}</title></circle>'
                   for (x,y),(day,val) in zip(points,values))
    last_value = values[-1][1]
    return f'''<svg viewBox="0 0 360 150" role="img" aria-label="{escape(labels[key])} trend, {len(values)} measurements, from {lo:g} to {hi:g}">
    <path d="M16 20H344 M16 66H344 M16 112H344" stroke="#293d50" stroke-dasharray="4 6"/>
    <g fill="none" stroke="#58d8c9" stroke-width="2" stroke-linejoin="round">{"".join(segments)}</g>
    <g fill="#58d8c9">{dots}</g>
    <text x="16" y="138" font-size="11" fill="#a6b8ca">{lo:g}–{hi:g}</text>
    <text x="344" y="138" text-anchor="end" font-size="11" fill="#a6b8ca">Latest {last_value:g}</text>
    </svg><span class="muted tiny">{len(values)} measurements · gaps not imputed</span>'''


def _period_cell(period, key):
    info = period["metrics"][key]
    value = info["latest_observed"] if key in ("vo2max", "ftp_w") else (
        info["sum_observed"] if key == "training_load" else info["mean_observed"])
    n, expected = info["observations"], period["expected_days"]
    details = f"{n}/{expected} days"
    if key in ("vo2max", "ftp_w") and info["latest_date"]:
        details += " · " + info["latest_date"]
    return (f'<td><b>{display(value)}</b><span class="cell-note">{escape(details)}</span></td>')


def _period_panel(periods, frequency):
    rows = []
    for p in reversed(periods):  # newest first
        label = escape(p["period"])
        partial = '<span class="badge">PARTIAL PERIOD</span>' if p["boundary_partial"] else ""
        coverage = p["record_coverage_pct"]
        count = f'{p["record_days"]}/{p["expected_days"]}'
        rows.append(f'<tr><th scope="row">{label}{partial}</th>'
                    f'<td><div class="coverage" role="img" aria-label="{coverage}% record coverage">'
                    f'<div style="width:{coverage}%"></div></div><b>{count}</b> days'
                    f'<span class="cell-note">{coverage}% in covered date range</span></td>'
                    + "".join(_period_cell(p,k) for k in LABELS) + '</tr>')
    heading = PERIOD_LABELS[frequency]
    return f'''<details class="period-panel"{" open" if frequency == "week" else ""}>
    <summary><b>{heading} calendar analytics</b><span>{len(periods)} periods</span></summary>
    <div class="table-wrap"><table><thead><tr><th>Period</th><th>Record coverage</th>
    <th>Sleep avg</th><th>HRV avg</th><th>Resting HR avg</th><th>Load sum*</th>
    <th>VO₂ max latest</th><th>FTP latest</th></tr></thead>
    <tbody>{"".join(rows)}</tbody></table></div></details>'''


def render_html(report):
    from .mentor import MENTOR_STYLE, TITLE, VISION, render_mentor, render_wellness_page
    if "series" not in report:
        return render_wellness_page(report["wellness"])
    mentor = render_mentor(report["wellness"]) if "wellness" in report else ""
    cycling_open="" if mentor else " open"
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
    calendars = "".join(_period_panel(report["calendar_views"][frequency], frequency)
                        for frequency in ("week", "month", "year"))
    extent_days = (date.fromisoformat(rows[-1]["date"]) - date.fromisoformat(rows[0]["date"])).days + 1
    global_coverage = round(report["record_count"]/extent_days*100, 1)
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <title>Evolution Performance · Daily report</title>
    <style>:root{{color-scheme:dark}}body{{margin:0;background:#071321;color:#edf7fb;font:16px system-ui,sans-serif}}
    main{{max-width:1180px;margin:auto;padding:32px}}header{{border-bottom:1px solid #33495b;padding-bottom:16px}}
    h1{{font-size:38px;letter-spacing:-1.4px;margin:8px 0}}small,.muted,span{{color:#a6b8ca}}
    .pill{{color:#58d8c9;font-weight:800;letter-spacing:2px;font-size:12px}}
    .kpis,.charts{{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px}}
    .kpis>div,article,.recommendation,.period-panel{{background:#12243a;border:1px solid #293d50;border-radius:16px;padding:18px}}
    .kpis strong{{display:block;font-size:36px;margin:6px 0;color:#58d8c9}}
    section{{margin:20px 0 30px}}.recommendation h2{{color:#58d8c9}}
    .charts article h3{{margin:0 0 8px}}svg{{display:block;width:100%}}
    .tiny{{font-size:12px}}.table-wrap{{overflow-x:auto}}
    table{{width:100%;border-collapse:collapse}}th,td{{border-bottom:1px solid #293d50;padding:11px;text-align:left;vertical-align:top}}
    thead th{{font-size:12px;text-transform:uppercase;letter-spacing:.45px;color:#a6b8ca}}
    .period-panel{{margin:12px 0}}summary{{cursor:pointer;padding:2px;display:flex;gap:12px;align-items:center}}
    summary:before{{content:'＋';color:#58d8c9;font-weight:700}}details[open]>summary:before{{content:'−'}}
    summary span{{margin-left:auto;font-size:13px}}.cell-note,.badge{{display:block;font-size:11px;color:#a6b8ca;white-space:nowrap}}
    .badge{{color:#eec480;font-weight:600;margin-top:6px;letter-spacing:.45px}}
    .coverage{{width:64px;height:6px;background:#2c4359;border-radius:8px;margin:3px 0 7px;overflow:hidden}}
    .coverage>div{{height:100%;background:#58d8c9}}
    footer{{color:#a6b8ca;font-size:13px}}@media(max-width:560px){{main{{padding:16px}}h1{{font-size:27px}}table{{font-size:12px}}}}
    {MENTOR_STYLE}</style></head><body><main><header><span class="pill">EVOLUTION / PERFORMANCE</span><h1>{TITLE}</h1><p class="muted">{VISION}</p>
    <div class="muted">{escape(rows[0]['date'])} – {escape(report['as_of'])} · {report['record_count']}/{extent_days} recorded days
    ({global_coverage}%) · Cycling dataset · Offline analytics</div></header>{mentor}
    <details class="period-panel cycling-panel"{cycling_open}><summary><b>Cycling performance</b><span>Training analytics and detailed history</span></summary><section class="kpis"><div><small>Readiness heuristic</small><strong>{display(score)}</strong><span>Against personal 14-day baseline</span></div>
    <div><small>Training load ratio</small><strong>{display(report['training_load']['recent_vs_prior_ratio'])}</strong><span>7 days vs prior 28 days</span></div>{trend_cards}</section>
    <section class="recommendation"><span class="pill">TODAY'S ACTION</span><h2>{escape(rec['label'])}</h2>
    <p>{escape(rec['action'])}</p><p class="muted">{escape(rec['reason'])}</p></section>
    <section><h2>Calendar trends</h2><p class="muted">Observed values only. A partial period intersects only part of its calendar range.
    *Load sum excludes missing values and is not extrapolated. Every metric shows its measurement count; VO₂ max / FTP use the latest measured value.</p>{calendars}</section>
    <section><h2>Daily metric trends</h2><div class="charts">{cards}</div></section>
    <section><h2>Why the readiness score?</h2><div class="table-wrap"><table><thead><tr><th>Metric</th><th>Latest</th><th>Baseline</th>
    <th>Score</th><th>Baseline days</th></tr></thead><tbody>{components}</tbody></table></div></section>
    </details><footer>{escape(report['disclaimer'])} No external scripts or requests are used.</footer>
    </main></body></html>"""
