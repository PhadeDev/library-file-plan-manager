"""TEMPORARY. docs/downloads/probe-row-width-4.json (round 3). Round 2 showed SharePoint drops rows that use a gradient background-image.
The fade is now 12 thin coloured blocks (flex children) along the bottom edge. Rows by @rowIndex % 3:
A fade + window-640, B plain 1px line + window-640 (control), C fade + window-560. Delete after the result is in."""
import json, io
v5 = json.load(io.open("docs/downloads/team-view-v5.json", encoding="utf-8"))
S = "toLowerCase(toString([$IsLimited]))"
LTD = "(%s == 'yes' || %s == 'true' || %s == '1')" % (S, S, S)
W = "@window.innerWidth"
row = v5["rowFormatter"]
st = row["style"]
st["width"] = "=if(@rowIndex %% 3 == 2, toString(%s - 560) + 'px', toString(%s - 640) + 'px')" % (W, W)
st["position"] = "relative"
isb = "@rowIndex %% 3 == 1" % ()
st["border-bottom"] = "=if(%s, '1px solid #D0C4CC', '0px none')" % isb

def mix(a, b, t):
    pa = [int(a[i:i+2], 16) for i in (1, 3, 5)]; pb = [int(b[i:i+2], 16) for i in (1, 3, 5)]
    return "#%02X%02X%02X" % tuple(round(x + (y - x) * t) for x, y in zip(pa, pb))
N = 12
segs = []
for i in range(N):
    t = max(0.0, (i - 4) / float(N - 5))
    segs.append({"elmType": "div", "style": {"flex-grow": "1", "height": "1px",
        "background-color": "=if(%s, '%s', '%s')" % (LTD, mix("#D0C4CC", "#E4E1E3", t), mix("#D0C4CC", "#FFFFFF", t))}})
line = {"elmType": "div", "style": {"position": "absolute", "left": "0px", "right": "0px", "bottom": "0px", "height": "1px",
        "display": "=if(%s, 'none', 'flex')" % isb}, "children": segs}
row["children"].append(line)

lab = row["children"][0]["children"][1]
base = lab["txtContent"]
lab["txtContent"] = "=" + base[1:] + " + if(@rowIndex % 3 == 0, '   [A: fade, window ' + toString(" + W + ") + ' minus 640]', if(@rowIndex % 3 == 1, '   [B: plain line, minus 640]', '   [C: fade, minus 560]'))"
s = json.dumps(v5, indent=2); json.loads(s)
io.open("docs/downloads/probe-row-width-4.json", "w", encoding="utf-8", newline="").write(s)
print("ok", len(s))
