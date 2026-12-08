"""One-paste test for full-width rows. Five strategies, applied to consecutive rows with @rowIndex % 5, each row labelled.
Writes docs/downloads/probe-row-width.json (NOT linked from the guide). Run from the repo root.
"""
import json
import io

SCHEMA = "https://developer.microsoft.com/json-schemas/sp/v2/view-formatting.schema.json"
LABELS = ["A: normal (current v5)", "B: min-width 1000px", "C: width 90vw", "D: width calc(100vw - 420px)", "E: width 1200px"]


def pick(*vals):
    # one value per strategy, chosen by row position
    s = "'%s'" % vals[4]
    for i in (3, 2, 1, 0):
        s = "if(@rowIndex %% 5 == %d, '%s', %s)" % (i, vals[i], s)
    return "=" + s


label_expr = "=" + "".join("if(@rowIndex %% 5 == %d, '%s', " % (i, LABELS[i]) for i in range(4)) + "'%s'" % LABELS[4] + ")" * 4

row = {
    "elmType": "a",
    "attributes": {"href": "=if(indexOf([$LibraryUrl], 'http') == 0, [$LibraryUrl], 'https://modgovuk.sharepoint.com' + [$LibraryUrl])", "target": "_self"},
    "style": {
        "display": "flex", "align-items": "center", "justify-content": "space-between", "box-sizing": "border-box",
        "margin-left": "62px", "padding": "12px 16px", "text-decoration": "none", "color": "#323E48",
        "border-bottom": "1px solid #D0C4CC", "border-left": "6px solid #532A45", "background-color": "#FFFFFF",
        "min-width": pick("0px", "1000px", "0px", "0px", "0px"),
        "width": pick("auto", "auto", "90vw", "calc(100vw - 420px)", "1200px"),
    },
    "children": [
        {"elmType": "span", "txtContent": "=if(toString([$PrettyName]) == '', [$Title], [$PrettyName])", "style": {"font-size": "15px", "font-weight": "600"}},
        {"elmType": "span", "txtContent": label_expr, "style": {"font-size": "12px", "font-weight": "700", "color": "#8E1537"}},
    ],
}
obj = {"$schema": SCHEMA, "hideSelection": True, "hideColumnHeader": True, "rowFormatter": row}
s = json.dumps(obj, indent=2)
json.loads(s)
for out in ("docs/downloads/", "C:/Users/Phaderon/Projects/SharePoint-HTML-Views-Test/file-plan-team-view/"):
    io.open(out + "probe-row-width.json", "w", encoding="utf-8", newline="").write(s)
print("probe written;", len(s), "chars")
print(row["style"]["width"][:160])
print(label_expr[:140])
