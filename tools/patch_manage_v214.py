"""Builds docs/downloads/scrManageLibraries-v2.14.yaml from v2.13: adds a 'Rename name' row button and a dialog that calls
FP-RenameLibraryTitle(App) (changes the library display name in SharePoint, the file plan Title and the permission index).
Run from the repo root: python tools/patch_manage_v214.py
"""
import io

D = 'docs/downloads/'
raw = io.open(D + 'scrManageLibraries-v2.13.yaml', encoding='utf-8', newline='').read()
nl = '\r\n' if '\r\n' in raw else '\n'
m = raw.replace('\r\n', '\n')

# 1. OnVisible: close the new dialog on a full reload as well
a = "            Set(varRenameVisible, false);\n            Set(varDeleteStatus, \"\"),\n"
assert m.count(a) == 1
m = m.replace(a, "            Set(varRenameVisible, false);\n            Set(varTitleVisible, false);\n            Set(varDeleteStatus, \"\"),\n")
a = "        Set(varRenameVisible, false);\n        Set(varDeleteStatus, \"\");\n"
assert m.count(a) == 1
m = m.replace(a, "        Set(varRenameVisible, false);\n        Set(varTitleVisible, false);\n        Set(varDeleteStatus, \"\");\n")

# 2. row button, placed before the overlay background that follows the gallery
VALID = 'Len(Trim(txtTitleNew.Text)) > 0 && Len(Trim(txtTitleNew.Text)) <= 200 && IsMatch(Trim(txtTitleNew.Text), "[^<>""|\\\\/#%*:?{}~]+") && Trim(txtTitleNew.Text) <> Trim(varTitleTarget.Name)'
row = (
    "            - btnRowRenameTitle:\n"
    "                Control: ModernButton@1.0.0\n"
    "                Properties:\n"
    "                  Appearance: =ButtonAppearance.Outline\n"
    "                  Height: =32\n"
    "                  OnSelect: |-\n"
    "                    =Set(varTitleTarget, ThisItem);\n"
    "                    Set(varTitleStatus, \"\");\n"
    "                    Set(varTitleStatusOk, false);\n"
    "                    Set(varTitleChecked, \"\");\n"
    "                    Set(varTitleSuggestion, Trim(Coalesce(ThisItem.Name, ThisItem.EffectiveName)));\n"
    "                    Reset(txtTitleNew);\n"
    "                    Set(varTitleVisible, true)\n"
    "                  Text: =\"Rename name\"\n"
    "                  Tooltip: =\"Change the library's name in SharePoint\"\n"
    "                  Visible: =ThisItem.RowType = \"Library\"\n"
    "                  Width: =128\n"
    "                  X: =1022\n"
    "                  Y: =58\n")
anchor = "      - recOverlayBg_1:\n"
assert m.count(anchor) == 1
m = m.replace(anchor, row + anchor)

# 3. refresh block reused from the existing Rename URL button (same data rebuild)
s = m.index("                      Refresh('PermissionIndex');")
e = m.index("                      Notify(\"Web address changed to \"")
refresh = m[s:e]
refresh = ''.join('        ' + l[22:] + '\n' if l.strip() else '\n' for l in refresh.rstrip('\n').split('\n'))
# refresh lines now at 8 + original-22 offset; the OnSelect body of the new button is indented 14, fix below


def lbl(name, y, h, text, size=12, bold=False, color="RGBA(80, 80, 100, 1)", visible="varTitleVisible", fill=None):
    s = ("      - %s:\n          Control: Label@2.5.1\n          Properties:\n"
         "            Font: =Font.'Open Sans'\n            Width: =632\n            X: =343\n"
         "            Color: =%s\n" % (name, color))
    if bold:
        s += "            FontWeight: =FontWeight.Semibold\n"
    if fill:
        s += "            Fill: =%s\n" % fill
    s += ("            Height: =%d\n            Size: =%d\n            Y: =%d\n            Text: |-\n              =%s\n            Visible: =%s\n"
          % (h, size, y, text, visible))
    return s


def btn(name, x, y, w, text, onselect, display, outline=False, danger=False):
    s = "      - %s:\n          Control: ModernButton@1.0.0\n          Properties:\n" % name
    if outline:
        s += "            Appearance: =ButtonAppearance.Outline\n"
    if danger:
        s += "            BasePaletteColor: =RGBA(190, 50, 50, 1)\n"
    s += "            DisplayMode: =%s\n            Height: =%d\n" % (display, 32 if y < 440 else 40)
    s += "            OnSelect: |-\n" + ''.join('              ' + l + '\n' for l in ('=' + onselect.strip('\n')).split('\n'))
    s += "            Text: =%s\n            Visible: =varTitleVisible\n            Width: =%d\n            X: =%d\n            Y: =%d\n" % (text, w, x, y)
    return s


overlay = (
    "      - recTitleOverlay:\n          Control: Classic/Button@2.2.0\n          Properties:\n"
    "            BorderThickness: =0\n            DisplayMode: =DisplayMode.View\n            Fill: =RGBA(0, 0, 0, 0.45)\n"
    "            Height: =768\n            HoverFill: =Self.Fill\n            PressedFill: =Self.Fill\n            Text: =\"\"\n"
    "            Visible: =varTitleVisible\n            Width: =1318\n"
    "      - recTitleCard:\n          Control: Classic/Button@2.2.0\n          Properties:\n"
    "            BorderColor: =RGBA(200, 202, 214, 1)\n            BorderThickness: =1\n            DisplayMode: =DisplayMode.View\n"
    "            Fill: =RGBA(255, 255, 255, 1)\n            Height: =440\n            HoverFill: =Self.Fill\n            PressedFill: =Self.Fill\n"
    "            RadiusBottomLeft: =12\n            RadiusBottomRight: =12\n            RadiusTopLeft: =12\n            RadiusTopRight: =12\n"
    "            Text: =\"\"\n            Visible: =varTitleVisible\n            Width: =680\n            X: =319\n            Y: =100\n"
)
overlay += lbl("lblTitleHeading", 116, 32, '"Change library name"', 18, True, "RGBA(30, 30, 45, 1)")
overlay += lbl("lblTitlePlanName", 156, 24, '"Shown in the app:  " & varTitleTarget.EffectiveName', 13, True, "RGBA(30, 30, 45, 1)")
overlay += lbl("lblTitleNow", 180, 24, '"Library name in SharePoint now:  " & If(IsBlank(varTitleTarget.Name), "(not recorded)", varTitleTarget.Name)', 13, True, "RGBA(30, 30, 45, 1)")
overlay += lbl("lblTitleNewLbl", 214, 24, '"New library name in SharePoint"', 13, True, "RGBA(30, 30, 45, 1)")
overlay += lbl("lblTitleHelp", 238, 40,
               '"Only the name people see changes. The web address stays the same; use Rename URL for that. Letters, numbers, spaces, hyphens, ampersands and brackets are fine."', 12)
overlay += (
    "      - txtTitleNew:\n          Control: ModernTextInput@1.1.2\n          Properties:\n"
    "            BorderColor: =RGBA(200, 202, 214, 1)\n            BorderThickness: =1\n            Color: =RGBA(30, 30, 45, 1)\n"
    "            Default: =varTitleSuggestion\n            Fill: =RGBA(255, 255, 255, 1)\n            Height: =44\n"
    "            Visible: =varTitleVisible\n            Width: =632\n            X: =343\n            Y: =286\n")
overlay += btn("btnTitleUsePlanName", 343, 336, 260, '"Use the name shown in the app"',
               "Set(varTitleSuggestion, Trim(varTitleTarget.EffectiveName));\nSet(varTitleChecked, \"\");\nSet(varTitleStatus, \"\");\nReset(txtTitleNew)",
               "If(varTitleBusy, DisplayMode.Disabled, DisplayMode.Edit)", outline=True)
overlay += lbl("lblTitleInline", 376, 22,
               'If(IsBlank(Trim(txtTitleNew.Text)), "", If(!IsMatch(Trim(txtTitleNew.Text), "[^<>""|\\\\/#%*:?{}~]+"), "That name uses a character that is not allowed.", If(Trim(txtTitleNew.Text) = Trim(varTitleTarget.Name), "That is the same as the current name.", "")))',
               12, False, "RGBA(176, 40, 30, 1)")
overlay += lbl("lblTitleStatus", 400, 52, 'varTitleStatus', 12, True, "If(varTitleStatusOk, RGBA(21, 62, 53, 1), RGBA(176, 40, 30, 1))",
               visible="varTitleVisible && !IsBlank(varTitleStatus)")
overlay += btn("btnTitleCancel", 343, 470, 140, '"Cancel"', "Set(varTitleVisible, false)",
               "If(varTitleBusy, DisplayMode.Disabled, DisplayMode.Edit)", outline=True)
check = (
    'Set(varTitleBusy, true);\nSet(varTitleStatusOk, false);\nSet(varTitleStatus, "Checking...");\nSet(varTitleError, false);\nSet(varTitleChecked, "");\n'
    'IfError(\n    Set(varTitleResp, \'FP-RenameLibraryTitle(App)\'.Run(varTitleTarget.LibraryUrl, Trim(txtTitleNew.Text), {Confirm: "CHECK"})),\n    Set(varTitleError, true)\n);\n'
    'Set(varTitleBusy, false);\n'
    'If(\n    varTitleError,\n    Set(varTitleStatus, "The check could not run. Make sure the FP-RenameLibraryTitle(App) flow is added to this app (Data panel) and turned on in Power Automate."),\n'
    '    Set(varTitleStatusOk, varTitleResp.Success);\n    Set(varTitleStatus, varTitleResp.Message);\n    If(varTitleResp.Success, Set(varTitleChecked, Trim(txtTitleNew.Text)))\n)')
overlay += btn("btnTitleCheck", 503, 470, 200, 'If(varTitleBusy, "Working...", "1. Check")', check,
               "If(varTitleBusy || !(%s), DisplayMode.Disabled, DisplayMode.Edit)" % VALID)
apply_ = (
    'Set(varTitleBusy, true);\nSet(varTitleStatusOk, false);\nSet(varTitleStatus, "Changing the name... this can take up to a minute.");\nSet(varTitleError, false);\n'
    'IfError(\n    Set(varTitleResp, \'FP-RenameLibraryTitle(App)\'.Run(varTitleTarget.LibraryUrl, Trim(txtTitleNew.Text), {Confirm: "RENAME"})),\n    Set(varTitleError, true)\n);\n'
    'Set(varTitleBusy, false);\n'
    'If(\n    varTitleError,\n    Set(varTitleStatus, "Something went wrong part-way. The name may or may not have changed. Open the library in SharePoint to check, then press Refresh."),\n'
    '    Set(varTitleStatusOk, varTitleResp.Success);\n    Set(varTitleStatus, varTitleResp.Message);\n    If(\n        varTitleResp.Success,\n        Set(varTitleChecked, "");\n'
    + refresh.replace('\n', '\n').rstrip('\n') + '\n'
    '        Notify("Library name changed to " & varTitleResp.NewTitle, NotificationType.Success);\n        Set(varTitleVisible, false)\n    )\n)')
overlay += btn("btnTitleNow", 775, 470, 200, '"2. Rename now"', apply_,
               "If(varTitleBusy || Trim(txtTitleNew.Text) <> varTitleChecked || IsBlank(varTitleChecked), DisplayMode.Disabled, DisplayMode.Edit)", danger=True)

if not m.endswith('\n'):
    m += '\n'
m += overlay
io.open(D + 'scrManageLibraries-v2.14.yaml', 'w', encoding='utf-8', newline='').write(m.replace('\n', nl))
print('written v2.14,', len(m), 'chars')
