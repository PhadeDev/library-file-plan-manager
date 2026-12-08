"""TEMPORARY. docs/downloads/probe-row-width-6.json (round 5), built from team-view-v6.json. v6 (window minus 280) overshoots on a narrow
embedded web part (~1265px). Tests by @rowIndex % 3, all with the fade line: A no width (container, ~7 columns x 192px = 1344px, as v5),
B fixed 1150px, C fixed 950px, B and C without flex-grow. Delete after the result is in."""
import json, io
j = json.load(io.open("docs/downloads/team-view-v6.json", encoding="utf-8"))
row = j["rowFormatter"]; st = row["style"]
st["width"] = "=if(@rowIndex % 3 == 0, 'auto', if(@rowIndex % 3 == 1, '1150px', '950px'))"
st["flex-grow"] = "=if(@rowIndex % 3 == 0, '1', '0')"
lab = row["children"][0]["children"][1]
b = lab["txtContent"]
lab["txtContent"] = "=" + b[1:] + " + if(@rowIndex % 3 == 0, '   [A: auto]', if(@rowIndex % 3 == 1, '   [B: 1150px]', '   [C: 950px]'))"
s = json.dumps(j, indent=2); json.loads(s)
io.open("docs/downloads/probe-row-width-6.json", "w", encoding="utf-8", newline="").write(s)
print("ok", len(s))
