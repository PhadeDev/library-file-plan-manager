"""TEMPORARY. Builds docs/downloads/probe-row-width-2.json from team-view-v5.json: three row-width strategies by @rowIndex % 3,
each row labelled with its letter and the window width the page reports. Delete after the result is in."""
import json, io
v5 = json.load(io.open("docs/downloads/team-view-v5.json", encoding="utf-8"))
row = v5["rowFormatter"]
W = "@window.innerWidth"
def wid(n):
    return "=if(@rowIndex %% 3 == 1, toString(%s - 220) + 'px', if(@rowIndex %% 3 == 2, toString(%s - 320) + 'px', 'auto'))" % (W, W)
row["style"]["width"] = wid(0)
row["style"]["max-width"] = "none"
lab = row["children"][0]["children"][1]
base = lab["txtContent"]
lab["txtContent"] = "=" + base[1:] + " + if(@rowIndex % 3 == 0, '   [A: v5 as it is]', if(@rowIndex % 3 == 1, '   [B: window ' + toString(" + W + ") + ' minus 220]', '   [C: window ' + toString(" + W + ") + ' minus 320]'))"
s = json.dumps(v5, indent=2); json.loads(s)
io.open("docs/downloads/probe-row-width-2.json", "w", encoding="utf-8", newline="").write(s)
print("ok", len(s))
