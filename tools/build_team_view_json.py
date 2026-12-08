"""Builds the SharePoint list-view JSON for team pages (docs/downloads/team-view-v7*.json).
v7 (08/12/2026): fixed row width ROW_WIDTH (1020px; 1100 gave a ~25px horizontal scroll on his embedded page). Found that the list minimum width = ticked columns x 192px (7 columns = 1344px), which widens the group headers on a narrow web part once a group is expanded. The guide now says to tick only 5 columns; width is not set from the window any more.
v6 (08/12/2026): full-width rows. The row is sized from the browser window (@window.innerWidth minus ROW_MINUS) because the list container only follows the ticked column widths. The bottom line is 12 thin coloured blocks that fade to nothing (a CSS gradient is rejected by SharePoint and drops the row), so a row that falls short does not look cut off. ROW_MINUS 280 was calibrated from Allan screenshots (minus 120 overshot by ~130px).
Run from the repo root: python tools/build_team_view_json.py
v5 (08/12/2026): v4 drew a second left stripe because the row had a wrapper div. The row is a single link element again (as v2)
and the indent is a left margin on it. No Open or New tab buttons, plain header (native chevron only), singular 'library'.
"""
import json
import io

SCHEMA = "https://developer.microsoft.com/json-schemas/sp/v2/view-formatting.schema.json"
S = "toLowerCase(toString([$IsLimited]))"
LTD = "(%s == 'yes' || %s == 'true' || %s == '1')" % (S, S, S)


def iff(a, b):
    return "=if(%s, '%s', '%s')" % (LTD, a, b)


name = "=if(toString([$PrettyName]) == '', [$Title], [$PrettyName])"
href = "=if(indexOf([$LibraryUrl], 'http') == 0, [$LibraryUrl], 'https://modgovuk.sharepoint.com' + [$LibraryUrl])"

# the whole line is one link. Limited rows keep an inline grey background (safe); normal rows get a hover tint from a class.
link = {
    "elmType": "a",
    "attributes": {"href": href, "target": "_self", "title": "Open this library",
                   "class": "=if(%s, '', 'ms-bgColor-neutralLighter--hover')" % LTD},
    "style": {"display": "flex", "align-items": "center", "justify-content": "space-between", "flex-grow": "1",
              "box-sizing": "border-box", "padding": "12px 16px", "text-decoration": "none", "color": "#323E48",
              "border-bottom": "1px solid #D0C4CC",
              "border-left": iff("6px solid #6B7A8D", "6px solid #532A45"),
              "background-color": iff("#E4E1E3", "#FFFFFF")},
    "children": [
        {"elmType": "span", "style": {"display": "flex", "align-items": "center"}, "children": [
            {"elmType": "span", "attributes": {"iconName": iff("Lock", "Library")},
             "style": {"font-size": "18px", "margin-right": "12px", "color": iff("#323E48", "#532A45")}},
            {"elmType": "span", "txtContent": name, "style": {"font-size": "15px", "font-weight": "600"}}]},
        {"elmType": "span", "txtContent": "Limited access",
         "style": {"display": iff("inline-block", "none"), "font-size": "12px", "font-weight": "700", "padding": "2px 10px",
                   "border": "1px solid #323E48", "border-radius": "12px", "color": "#323E48"}},
    ],
}

ROW_WIDTH = 1020
link["style"]["margin-left"] = "62px"
link["style"]["position"] = "relative"
link["style"]["width"] = "%dpx" % ROW_WIDTH
link["style"]["flex-grow"] = "0"
link["style"]["flex-shrink"] = "0"
del link["style"]["border-bottom"]


def mix(a, b, t):
    pa = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    pb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02X%02X%02X" % tuple(round(x + (y - x) * t) for x, y in zip(pa, pb))


N = 12
segs = [{"elmType": "div", "style": {"flex-grow": "1", "height": "1px",
         "background-color": iff(mix("#D0C4CC", "#E4E1E3", max(0.0, (i - 4) / float(N - 5))),
                                 mix("#D0C4CC", "#FFFFFF", max(0.0, (i - 4) / float(N - 5))))}} for i in range(N)]
link["children"].append({"elmType": "div", "style": {"position": "absolute", "left": "0px", "right": "0px", "bottom": "0px",
                                                       "height": "1px", "display": "flex"}, "children": segs})
row = link

header = {
    "elmType": "div",
    "style": {"display": "flex", "align-items": "center", "justify-content": "space-between", "box-sizing": "border-box",
              "width": "100%", "padding": "12px 16px", "background-color": "#153E35", "color": "#FFFFFF"},
    "children": [
        {"elmType": "span", "txtContent": "=if(toString(@group.fieldData) == '' || toString(@group.fieldData) == 'zzz Other', 'Other libraries', @group.fieldData)",
         "style": {"font-size": "16px", "font-weight": "700"}},
        {"elmType": "span",
         "txtContent": "=toString(@group.count) + if(toString(@group.count) == '1', ' library', ' libraries')",
         "style": {"font-size": "13px"}},
    ],
}

base = {"$schema": SCHEMA, "hideSelection": True, "hideColumnHeader": True, "rowFormatter": row}
full = dict(base)
full["groupProps"] = {"headerFormatter": header}

for out in ("docs/downloads/", "C:/Users/Phaderon/Projects/SharePoint-HTML-Views-Test/file-plan-team-view/"):
    for fn, obj in (("team-view-v7.json", full), ("team-view-v7-safe.json", base)):
        s = json.dumps(obj, indent=2)
        json.loads(s)
        io.open(out + fn, "w", encoding="utf-8", newline="").write(s)
print("written v7 (main and safe), valid JSON")
