"""TEMPORARY. Builds docs/downloads/probe-row-width-3.json from team-view-v5.json.
Round 2 of the width test: Allan's screenshot showed window width minus 220 overshoots by about 370px (list area is ~1430px wide in a 1874px window).
Rows by @rowIndex % 3: A fade + window-640, B plain line + window-640, C fade + window-740. Delete after the result is in."""
import json, io
v5 = json.load(io.open("docs/downloads/team-view-v5.json", encoding="utf-8"))
row = v5["rowFormatter"]
W = "@window.innerWidth"
row["style"]["width"] = "=if(@rowIndex %% 3 == 2, toString(%s - 740) + 'px', toString(%s - 640) + 'px')" % (W, W)
FADE = "linear-gradient(to right, #D0C4CC 0%, #D0C4CC 50%, rgba(208,196,204,0) 100%)"
isb = "@rowIndex %% 3 == 1" % ()
row["style"]["border-bottom"] = "=if(%s, '1px solid #D0C4CC', '0px none')" % isb
row["style"]["background-image"] = "=if(%s, 'none', '%s')" % (isb, FADE)
row["style"]["background-size"] = "100% 1px"
row["style"]["background-position"] = "left bottom"
row["style"]["background-repeat"] = "no-repeat"
lab = row["children"][0]["children"][1]
base = lab["txtContent"]
lab["txtContent"] = "=" + base[1:] + " + if(@rowIndex % 3 == 0, '   [A: fade, window ' + toString(" + W + ") + ' minus 640]', if(@rowIndex % 3 == 1, '   [B: plain line, minus 640]', '   [C: fade, minus 740]'))"
s = json.dumps(v5, indent=2); json.loads(s)
io.open("docs/downloads/probe-row-width-3.json", "w", encoding="utf-8", newline="").write(s)
print("ok", len(s))
