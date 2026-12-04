"""Builds the SharePoint list-view JSON for team pages (docs/downloads/team-view-v3*.json).
Run from the repo root: python tools/build_team_view_json.py
v3 (04/12/2026): rows indented under the green header, name link plus Open and New tab buttons, hover highlight,
'Show / hide' cue in the header, singular 'library'.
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


def btn(label, target, filled, icon=None):
    kids = []
    if icon:
        kids.append({"elmType": "span", "attributes": {"iconName": icon}, "style": {"font-size": "14px", "margin-right": "6px"}})
    kids.append({"elmType": "span", "txtContent": label})
    attrs = {"href": href, "target": target, "title": label + " this library"}
    if target == "_blank":
        attrs["rel"] = "noopener noreferrer"
    return {
        "elmType": "a",
        "attributes": attrs,
        "style": {"display": "inline-flex", "align-items": "center", "box-sizing": "border-box", "padding": "6px 14px",
                  "margin-left": "8px", "border-radius": "4px", "border": "2px solid #532A45", "font-size": "13px",
                  "font-weight": "700", "text-decoration": "none",
                  "background-color": "#532A45" if filled else "#FFFFFF",
                  "color": "#FFFFFF" if filled else "#532A45"},
        "children": kids,
    }


card = {
    "elmType": "div",
    "attributes": {"class": "=if(%s, 'ms-bgColor-neutralLight ms-bgColor-neutralQuaternaryAlt--hover', 'ms-bgColor-neutralLighter--hover')" % LTD},
    "style": {"display": "flex", "align-items": "center", "justify-content": "space-between", "flex-grow": "1",
              "box-sizing": "border-box", "padding": "8px 16px", "border-bottom": "1px solid #D0C4CC",
              "border-left": iff("6px solid #6B7A8D", "6px solid #532A45")},
    "children": [
        {"elmType": "span", "style": {"display": "flex", "align-items": "center", "min-width": "0"}, "children": [
            {"elmType": "span", "attributes": {"iconName": iff("Lock", "Library")},
             "style": {"font-size": "18px", "margin-right": "12px", "color": iff("#323E48", "#532A45")}},
            {"elmType": "a", "txtContent": name, "attributes": {"href": href, "target": "_self", "title": "Open this library"},
             "style": {"font-size": "15px", "font-weight": "600", "color": "#323E48", "text-decoration": "none"}}]},
        {"elmType": "span", "style": {"display": "flex", "align-items": "center"}, "children": [
            {"elmType": "span", "txtContent": "Limited access",
             "style": {"display": iff("inline-block", "none"), "font-size": "12px", "font-weight": "700", "padding": "2px 10px",
                       "margin-right": "4px", "border": "1px solid #323E48", "border-radius": "12px", "color": "#323E48"}},
            btn("Open", "_self", True),
            btn("New tab", "_blank", False, "OpenInNewWindow")]},
    ],
}

row = {
    "elmType": "div",
    "style": {"display": "flex", "width": "100%", "box-sizing": "border-box", "padding-left": "58px"},
    "children": [card],
}

header = {
    "elmType": "div",
    "style": {"display": "flex", "align-items": "center", "justify-content": "space-between", "box-sizing": "border-box",
              "width": "100%", "padding": "12px 16px", "background-color": "#153E35", "color": "#FFFFFF", "cursor": "pointer"},
    "children": [
        {"elmType": "span", "txtContent": "=if(toString(@group.fieldData) == '' || toString(@group.fieldData) == 'zzz Other', 'Other libraries', @group.fieldData)",
         "style": {"font-size": "16px", "font-weight": "700"}},
        {"elmType": "span", "style": {"display": "flex", "align-items": "center"}, "children": [
            {"elmType": "span",
             "txtContent": "=toString(@group.count) + if(@group.count == 1, ' library', ' libraries')",
             "style": {"font-size": "13px", "margin-right": "18px"}},
            {"elmType": "span", "style": {"display": "flex", "align-items": "center", "padding": "4px 12px", "border": "2px solid #FFFFFF",
                                          "border-radius": "14px", "font-size": "13px", "font-weight": "700"}, "children": [
                {"elmType": "span", "txtContent": "Show / hide", "style": {"margin-right": "6px"}},
                {"elmType": "span", "attributes": {"iconName": "ChevronDown"}, "style": {"font-size": "16px"}}]}]},
    ],
}

base = {"$schema": SCHEMA, "hideSelection": True, "hideColumnHeader": True, "rowFormatter": row}
full = dict(base)
full["groupProps"] = {"headerFormatter": header}

for out in ("docs/downloads/", "C:/Users/Phaderon/Projects/SharePoint-HTML-Views-Test/file-plan-team-view/"):
    for fn, obj in (("team-view-v3.json", full), ("team-view-v3-safe.json", base)):
        s = json.dumps(obj, indent=2)
        json.loads(s)
        io.open(out + fn, "w", encoding="utf-8", newline="").write(s)
print("written v3 (main and safe), valid JSON")
