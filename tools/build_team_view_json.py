"""Builds the SharePoint list-view JSON for team pages (docs/downloads/team-view-v4*.json).
Run from the repo root: python tools/build_team_view_json.py
v4 (04/12/2026, after Allan's feedback): the whole library row is one link (as in v2), no Open or New tab buttons,
rows indented under the green header, header left plain (native chevron only), singular 'library'.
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

row = {
    "elmType": "div",
    "style": {"display": "flex", "width": "100%", "box-sizing": "border-box", "padding-left": "58px"},
    "children": [link],
}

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
    for fn, obj in (("team-view-v4.json", full), ("team-view-v4-safe.json", base)):
        s = json.dumps(obj, indent=2)
        json.loads(s)
        io.open(out + fn, "w", encoding="utf-8", newline="").write(s)
print("written v4 (main and safe), valid JSON")
