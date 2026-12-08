"""Builds the FP-RenameLibraryTitle(App) flow package (08/12/2026).
Changes the display name (title) of one document library in SharePoint, then updates the LibraryFilePlan row (Title) and the
PermissionIndex rows (LibraryTitle). The web address is NOT changed (that is FP-RenameLibrary(App)).
Run: python tools/build_rename_title_flow.py OUT.zip
Same pattern as build_rename_library_flow.py: check first (Confirm other than RENAME), then change.
"""
import json, sys, uuid, zipfile

OUT = sys.argv[1]
FLOW_ID, RES_ID, API_ID, CONN_ID = (str(uuid.uuid4()) for _ in range(4))
NAME = "FP-RenameLibraryTitle(App)"
DESC = ("Changes the display name (title) of one document library in SharePoint, then keeps LibraryFilePlan and PermissionIndex in step. "
        "The web address does not change. Does nothing but check unless Confirm is RENAME.")
ICON = "https://static.powerapps.com/resource/ppcr/releases/v1.0.1827/1.0.1827.4913/sharepointonline/icon.png"
MAIN = "https://modgovuk.sharepoint.com/teams/1598"
CCF = "https://modgovuk.sharepoint.com/teams/1598/CCF"
AUTH = {"value": "@json(decodeBase64(triggerOutputs().headers['X-MS-APIM-Tokens']))['$ConnectionKey']", "type": "Raw"}
HOST = {"apiId": "/providers/Microsoft.PowerApps/apis/shared_sharepointonline", "connectionName": "shared_sharepointonline", "operationId": "HttpRequest"}


def o(n):
    return "outputs('%s')" % n


LIB, NEWT, CUR = o("Lib_Url"), o("New_Title"), o("Current_Title")
esc_old = "replace(%s, decodeUriComponent('%%27'), decodeUriComponent('%%27%%27'))" % LIB
DONE = ["Succeeded", "Failed", "TimedOut"]

manifest = {
    "schema": "1.0",
    "details": {"displayName": NAME, "description": DESC, "createdTime": "2026-12-08T11:00:00.0000000Z",
                "packageTelemetryId": "00000000-0000-0000-0000-000000000000", "creator": "N/A", "sourceEnvironment": ""},
    "resources": {
        RES_ID: {"type": "Microsoft.Flow/flows", "suggestedCreationType": "New", "creationType": "New, Update",
                 "details": {"displayName": NAME}, "configurableBy": "User", "hierarchy": "Root", "dependsOn": [API_ID, CONN_ID]},
        API_ID: {"id": "/providers/Microsoft.PowerApps/apis/shared_sharepointonline", "name": "shared_sharepointonline",
                 "type": "Microsoft.PowerApps/apis", "suggestedCreationType": "Existing",
                 "details": {"displayName": "SharePoint", "iconUri": ICON}, "configurableBy": "System", "hierarchy": "Child", "dependsOn": []},
        CONN_ID: {"type": "Microsoft.PowerApps/apis/connections", "suggestedCreationType": "Existing", "creationType": "Existing",
                  "details": {"displayName": "Your SharePoint connection", "iconUri": ICON}, "configurableBy": "User", "hierarchy": "Child", "dependsOn": [API_ID]},
    },
}

trigger = {"manual": {"type": "Request", "kind": "PowerAppV2", "inputs": {"schema": {"type": "object", "properties": {
    "LibraryUrl": {"type": "string", "title": "Library to change: its address, e.g. /teams/1598/My_Library", "x-ms-content-hint": "TEXT"},
    "NewTitle": {"type": "string", "title": "New display name of the library, e.g. Pipes & Drums", "x-ms-content-hint": "TEXT"},
    "Confirm": {"type": "string", "title": "Type RENAME to really change it. Anything else only checks.", "x-ms-content-hint": "TEXT"},
}, "required": ["LibraryUrl", "NewTitle"]}}}}

forbidden = ["'<'", "'>'", "decodeUriComponent('%22')", "'|'", "decodeUriComponent('%5C')", "'/'", "'#'", "'%'", "'*'", "':'", "'?'", "'{'", "'}'", "'~'"]
safe_checks = ["not(empty(%s))" % NEWT, "lessOrEquals(length(%s), 200)" % NEWT, "not(startsWith(%s, '.'))" % NEWT,
               "not(endsWith(%s, '.'))" % NEWT] + ["not(contains(%s, %s))" % (NEWT, c) for c in forbidden]


def resp(ok, dry, msg, run_after):
    return {"runAfter": run_after, "type": "Response", "kind": "PowerApp", "inputs": {
        "schema": {"type": "object", "properties": {"Success": {"type": "boolean"}, "DryRun": {"type": "boolean"},
                   "OldTitle": {"type": "string"}, "NewTitle": {"type": "string"}, "Message": {"type": "string"}}},
        "statusCode": 200,
        "body": {"Success": ok, "DryRun": dry, "OldTitle": "@{%s}" % CUR, "NewTitle": "@{%s}" % NEWT, "Message": msg}}}


not_allowed_msg = (
    "@{if(not(" + o("Path_Is_Valid") + "), 'Not changed: that is not a library address this can change. It must be a library directly under /teams/1598/ or /teams/1598/CCF/, for example /teams/1598/My_Library.', "
    "if(not(" + o("Is_Library") + "), 'Not changed: no document library was found at that address.', "
    "if(not(" + o("Title_Is_Safe") + "), 'Not changed: the new name is empty, too long, or uses a character that is not allowed. Letters, numbers, spaces, hyphens, ampersands and brackets are fine.', "
    "'Not changed: the new name is the same as the current one.')))}")

dry_msg = (
    "@{concat('Check passed, nothing changed. This would rename the library from ', decodeUriComponent('%22'), " + CUR + ", decodeUriComponent('%22'), ' to ', decodeUriComponent('%22'), " + NEWT + ", decodeUriComponent('%22'), ' in SharePoint. The web address stays the same.', "
    "if(greater(length(body('Get_Tracked_Row')?['d']?['results']), 0), ' It is tracked in the file plan, so that record and the permission search will be updated too.', ' It is not tracked in the file plan, so only SharePoint changes.'))}")

done_msg = (
    "@{concat('Done. The library is now called ', decodeUriComponent('%22'), " + NEWT + ", decodeUriComponent('%22'), ' in SharePoint.', "
    "if(equals(actions('Apply_to_each_Index_Row')?['status'], 'Succeeded'), '', ' The permission search was not updated: run Rebuild Permission Index.'), "
    "if(equals(actions('If_Tracked')?['status'], 'Succeeded'), '', ' The file plan record was not updated: press Refresh in the app or edit it by hand.'))}")


def http(method, uri, dataset, headers, body=None):
    p = {"dataset": dataset, "parameters/method": method, "parameters/uri": uri, "parameters/headers": headers}
    if body is not None:
        p["parameters/body"] = body
    return {"type": "OpenApiConnection", "inputs": {"parameters": p, "host": HOST, "authentication": AUTH}}


JSON_H = {"Accept": "application/json;odata=verbose", "Content-Type": "application/json;odata=verbose", "IF-MATCH": "*", "X-HTTP-Method": "MERGE"}

rename_branch = {
    "Rename_List_Title": {"runAfter": {}, **http("POST", "_api/web/GetList('@{" + esc_old + "}')", "@" + o("Site_Url"), JSON_H,
        "{\"__metadata\":{\"type\":\"SP.List\"},\"Title\":\"@{" + NEWT + "}\"}")},
    "Get_Index_Rows": {"runAfter": {"Rename_List_Title": ["Succeeded"]}, **http("GET",
        "_api/web/lists/getbytitle('PermissionIndex')/items?$filter=LibraryUrl eq '@{encodeUriComponent(" + esc_old + ")}'&$select=Id&$top=5000", MAIN,
        {"Accept": "application/json;odata=verbose"})},
    "Select_Index_Ids": {"runAfter": {"Get_Index_Rows": ["Succeeded"]}, "type": "Select",
        "inputs": {"from": "@body('Get_Index_Rows')?['d']?['results']", "select": "@item()?['Id']"}},
    "Apply_to_each_Index_Row": {"runAfter": {"Select_Index_Ids": ["Succeeded"]}, "type": "Foreach", "foreach": "@body('Select_Index_Ids')",
        "runtimeConfiguration": {"concurrency": {"repetitions": 20}},
        "actions": {"Update_Index_Row": {"runAfter": {}, **http("POST",
            "_api/web/lists/getbytitle('PermissionIndex')/items(@{items('Apply_to_each_Index_Row')})", MAIN, JSON_H,
            "{\"__metadata\":{\"type\":\"SP.Data.PermissionIndexListItem\"},\"LibraryTitle\":\"@{" + NEWT + "}\"}")}}},
    "If_Tracked": {"runAfter": {"Apply_to_each_Index_Row": DONE}, "type": "If",
        "expression": {"greater": ["@length(body('Get_Tracked_Row')?['d']?['results'])", 0]},
        "actions": {"Update_Tracked_Row": {"runAfter": {}, **http("POST",
            "_api/web/lists/getbytitle('LibraryFilePlan')/items(@{body('Get_Tracked_Row')?['d']?['results'][0]?['Id']})", MAIN, JSON_H,
            "{\"__metadata\":{\"type\":\"SP.Data.LibraryFilePlanListItem\"},\"Title\":\"@{" + NEWT + "}\"}")}},
        "else": {"actions": {}}},
    "Response_Renamed": resp(True, False, done_msg, {"If_Tracked": DONE}),
}

actions = {
    "Lib_Url_A": {"runAfter": {}, "type": "Compose", "inputs": "@trim(replace(trim(coalesce(triggerBody()?['LibraryUrl'], '')), 'https://modgovuk.sharepoint.com', ''))"},
    "Lib_Url_B": {"runAfter": {"Lib_Url_A": ["Succeeded"]}, "type": "Compose",
        "inputs": "@if(contains(outputs('Lib_Url_A'), '/'), outputs('Lib_Url_A'), concat('/teams/1598/', outputs('Lib_Url_A')))"},
    "Lib_Url": {"runAfter": {"Lib_Url_B": ["Succeeded"]}, "type": "Compose",
        "inputs": "@if(and(greater(length(outputs('Lib_Url_B')), 1), endsWith(outputs('Lib_Url_B'), '/')), substring(outputs('Lib_Url_B'), 0, sub(length(outputs('Lib_Url_B')), 1)), outputs('Lib_Url_B'))"},
    "New_Title": {"runAfter": {"Lib_Url": ["Succeeded"]}, "type": "Compose", "inputs": "@trim(coalesce(triggerBody()?['NewTitle'], ''))"},
    "Title_Is_Safe": {"runAfter": {"New_Title": ["Succeeded"]}, "type": "Compose", "inputs": "@and(" + ", ".join(safe_checks) + ")"},
    "Site_Prefix": {"runAfter": {"Title_Is_Safe": ["Succeeded"]}, "type": "Compose",
        "inputs": "@if(startsWith(toLower(%s), '/teams/1598/ccf/'), '/teams/1598/CCF/', '/teams/1598/')" % LIB},
    "Current_Segment": {"runAfter": {"Site_Prefix": ["Succeeded"]}, "type": "Compose",
        "inputs": "@if(startsWith(toLower(%s), toLower(%s)), substring(%s, length(%s)), '')" % (LIB, o("Site_Prefix"), LIB, o("Site_Prefix"))},
    "Path_Is_Valid": {"runAfter": {"Current_Segment": ["Succeeded"]}, "type": "Compose",
        "inputs": "@and(not(empty(%s)), not(contains(%s, '/')), not(contains(%s, '..')), "
                  "not(contains(createArray('lists','sitepages','siteassets','_catalogs','_layouts','_api','forms','ccf'), toLower(%s))))"
                  % (o("Current_Segment"), o("Current_Segment"), LIB, o("Current_Segment"))},
    "Site_Url": {"runAfter": {"Path_Is_Valid": ["Succeeded"]}, "type": "Compose",
        "inputs": "@if(startsWith(toLower(%s), '/teams/1598/ccf/'), '%s', '%s')" % (LIB, CCF, MAIN)},
    "Get_List": {"runAfter": {"Site_Url": ["Succeeded"]}, **http("GET",
        "_api/web/GetList('@{" + esc_old + "}')?$select=Id,Title,BaseTemplate", "@" + o("Site_Url"), {"Accept": "application/json;odata=verbose"})},
    "Is_Library": {"runAfter": {"Get_List": DONE}, "type": "Compose",
        "inputs": "@and(equals(actions('Get_List')?['status'], 'Succeeded'), equals(body('Get_List')?['d']?['BaseTemplate'], 101))"},
    "Current_Title": {"runAfter": {"Is_Library": ["Succeeded"]}, "type": "Compose",
        "inputs": "@if(equals(actions('Get_List')?['status'], 'Succeeded'), coalesce(body('Get_List')?['d']?['Title'], ''), '')"},
    "Get_Tracked_Row": {"runAfter": {"Current_Title": ["Succeeded"]}, **http("GET",
        "_api/web/lists/getbytitle('LibraryFilePlan')/items?$filter=LibraryUrl eq '@{encodeUriComponent(" + esc_old + ")}'&$select=Id&$top=1", MAIN,
        {"Accept": "application/json;odata=verbose"})},
    "If_Allowed": {"runAfter": {"Get_Tracked_Row": ["Succeeded"]}, "type": "If",
        "expression": {"and": [
            {"equals": ["@" + o("Title_Is_Safe"), True]},
            {"equals": ["@" + o("Path_Is_Valid"), True]},
            {"equals": ["@" + o("Is_Library"), True]},
            {"not": {"equals": ["@" + CUR, "@" + NEWT]}}]},
        "actions": {"If_Confirmed": {"runAfter": {}, "type": "If",
            "expression": {"equals": ["@toUpper(coalesce(triggerBody()?['Confirm'], ''))", "RENAME"]},
            "actions": rename_branch,
            "else": {"actions": {"Response_Dry_Run": resp(True, True, dry_msg, {})}}}},
        "else": {"actions": {"Response_Not_Allowed": resp(False, False, not_allowed_msg, {})}}},
}

definition = {"name": FLOW_ID, "id": "/providers/Microsoft.Flow/flows/" + FLOW_ID, "type": "Microsoft.Flow/flows",
    "properties": {"apiId": "/providers/Microsoft.PowerApps/apis/shared_logicflows", "displayName": NAME,
        "connectionReferences": {"shared_sharepointonline": {"connectionName": "a3a09ec6fc274de596228408c04aa18d", "source": "Invoker",
            "id": "/providers/Microsoft.PowerApps/apis/shared_sharepointonline", "tier": "NotSpecified", "apiName": "sharepointonline",
            "isProcessSimpleApiReferenceConversionAlreadyDone": False}},
        "definition": {"$schema": "https://schema.management.azure.com/providers/Microsoft.Logic/schemas/2016-06-01/workflowdefinition.json#",
            "contentVersion": "1.0.0.0",
            "parameters": {"$authentication": {"defaultValue": {}, "type": "SecureObject"}, "$connections": {"defaultValue": {}, "type": "Object"}},
            "triggers": trigger, "actions": actions},
        "flowFailureAlertSubscribed": False, "isManaged": False}}

base = "Microsoft.Flow/flows/" + RES_ID + "/"
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("manifest.json", json.dumps(manifest))
    z.writestr("Microsoft.Flow/flows/manifest.json", json.dumps({"packageSchemaVersion": "1.0", "flowAssets": {"assetPaths": [RES_ID]}}))
    z.writestr(base + "apisMap.json", json.dumps({"shared_sharepointonline": API_ID}))
    z.writestr(base + "connectionsMap.json", json.dumps({"shared_sharepointonline": CONN_ID}))
    z.writestr(base + "definition.json", json.dumps(definition))
print("wrote", OUT, "flow", RES_ID)
