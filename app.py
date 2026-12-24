import pandas as pd
from flask import Flask, Response, render_template_string, request

app = Flask(__name__)

PAGE = """<!doctype html><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Electricity Loss and Theft Finder</title>
<style>
body{margin:0;font-family:sans-serif;background:#071426;color:#f4f8ff}
main{max-width:1000px;margin:auto;padding:24px}h1{color:#ffc13d}
form,.scroll{background:#10294d;border-radius:12px;padding:16px;margin-bottom:16px;overflow-x:auto}
label{display:inline-block;margin-right:16px}input{width:80px;padding:8px}
button,a{background:#ffc13d;color:#071426;border:0;border-radius:8px;padding:10px 18px;font-weight:700;text-decoration:none}
table{width:100%;border-collapse:collapse}th,td{padding:10px;text-align:left;border-bottom:1px solid #2b4d7a}
</style>
<main><h1>Electricity Loss and Theft Finder</h1>
<form>
<label>Inspectors <input type="number" name="inspectors" min="1" value="{{ i }}"></label>
<label>Visits per day <input type="number" name="visits" min="1" value="{{ v }}"></label>
<label>Days <input type="number" name="days" min="1" value="{{ d }}"></label>
<button>Make visit list</button></form>
<p>Capacity: {{ capacity }} visits. Showing {{ rows|length }} meters.
<a href="/download?inspectors={{ i }}&visits={{ v }}&days={{ d }}">Download list</a></p>
<div class="scroll"><table><tr><th>Rank</th><th>Meter</th><th>Score</th><th>Reason</th></tr>
{% for r in rows %}<tr><td>{{ loop.index }}</td><td>{{ r.meter }}</td><td>{{ r.final }}</td><td>{{ r.reason }}</td></tr>{% endfor %}
</table></div>
<p>Made-up test meters. A flag is not proof of theft.</p></main>"""


def visit_list():
    i, v, d = (max(request.args.get(n, default, type=int), 1)
               for n, default in (("inspectors", 2), ("visits", 4), ("days", 5)))
    table = pd.read_csv("inspection_list.csv").round(1)
    table = table.sort_values("final", ascending=False).head(i * v * d)
    return i, v, d, table


@app.route("/")
def home():
    i, v, d, table = visit_list()
    return render_template_string(PAGE, i=i, v=v, d=d, capacity=i * v * d,
                                  rows=table.to_dict("records"))


@app.route("/download")
def download():
    table = visit_list()[3]
    return Response(table.to_csv(index=False), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=visit_list.csv"})
