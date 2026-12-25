"""Build the checked-in static demo from known synthetic fixtures only.

Run from the repository root: python3 -m scripts.generate_static_demo
Does not accept arbitrary user exports or output paths.
"""
from pathlib import Path
from performance_lab.analytics import analyze, read_days
from performance_lab.report import render_html
from performance_lab.wellness import evaluate_wellness, read_wellness


def main():
    root=Path(__file__).resolve().parents[1]
    report=analyze(read_days(root/"data"/"long_demo.csv"))
    report["wellness"]=evaluate_wellness(read_wellness(root/"data"/"wellness_demo.json"))
    html=render_html(report).replace(
        '<body><main><header>', '<body><main><div style="margin:0 0 16px;padding:10px 14px;border:1px solid #e5c990;background:#fff8eb;border-radius:9px;color:#854d0e;font-weight:700">SYNTHETIC DEMO · All source dates and values are fictional. Form entries stay in this browser session.</div><header>', 1)
    target=root/"docs"/"demo"/"index.html"
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text("\n".join(line.rstrip() for line in html.splitlines())+"\n",encoding="utf-8")
    print(f"Static synthetic demo rebuilt: {target}")


if __name__=="__main__":
    main()
