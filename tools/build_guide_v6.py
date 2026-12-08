"""Builds docs/index.html (guide v6.0): do-this-only, code collapsed under a visible Copy button.

Sources (all existing, nothing re-typed):
  screens  : docs/downloads/*.yaml (three), and the YAML already embedded in docs/screens/scrGroupSearch.html and
             scrEditLibraries.html (read before those old pages are deleted)
  OnStart  : the App.OnStart card in the previous docs/index.html (read from git HEAD)
  JSON     : docs/downloads/team-view-v7*.json
Run from the repo root:  python tools/build_guide_v6.py
"""
import html
import io
import json
import re
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')


def esc(s):
    return html.escape(s, quote=False)


def read(path):
    return io.open(path, encoding='utf-8', newline='').read().replace('\r\n', '\n')


def embedded_yaml(page):
    t = io.open(page, encoding='utf-8').read()
    i = t.index('const yaml = ') + len('const yaml = ')
    val, _ = json.JSONDecoder().raw_decode(t[i:])
    return val.replace('\r\n', '\n')


def onstart_from_head():
    old = subprocess.run(['git', 'show', 'HEAD:docs/index.html'], capture_output=True, text=True, encoding='utf-8').stdout.replace('\r\n', '\n')
    i = old.index('<span>App.OnStart v3.18</span>')
    a = old.index('<pre>', i) + len('<pre>')
    b = old.index('</pre>', a)
    return html.unescape(old[a:b]).strip('\n')


import os


def keep(path, make):
    # first run: extract from the old guide / copy pages and save; later runs read the saved file
    if os.path.exists(path):
        return read(path)
    v = make()
    io.open(path, 'w', encoding='utf-8', newline='').write(v)
    return v


SCREENS = [
    ('scrFilePlan', 'v2.14', read('docs/downloads/scrFilePlan-v2.14.yaml'),
     'Browse screen for everyone: libraries listed A to Z by the name shown on each row, search, Team, Sub-Team and Library accordion, Open and Copy buttons, a padlock on Limited libraries. Admins also see Refresh and Manage Libraries.',
     None),
    ('scrAdminCreateLibrary', 'v2.3', read('docs/downloads/scrAdminCreateLibrary-v2.3.yaml'),
     'Admins only. Three-step wizard to create or register a library, a waiting list on the right, and the Permission Index button.',
     None),
    ('scrManageLibraries', 'v2.14', read('docs/downloads/scrManageLibraries-v2.14.yaml'),
     'Admins only. File counts and dates, bulk delete, Rename URL, Rename name (the library name in SharePoint), a one-click Edit button on each library, Email CSV, and send libraries to the edit cart. Coming back from the edit screen keeps your search and filters. Paste together with scrEditLibraries v2.5.',
     'Add the flows <code>FP-RenameLibrary(App)</code>, <code>FP-RenameLibraryTitle(App)</code> (section 3, create as new) and <code>FP-EmailLibraryCsv(App)</code> under Data, and the <code>LibraryFileCount</code> column (section 4), before pasting.'),
    ('scrGroupSearch', 'v3.16', keep('docs/downloads/scrGroupSearch-v3.16.yaml', lambda: embedded_yaml('docs/screens/scrGroupSearch.html')),
     'Search by group or library name. Reads the PermissionIndex list.',
     'Needs the App.OnStart in section 5.'),
    ('scrEditLibraries', 'v2.5', read('docs/downloads/scrEditLibraries-v2.5.yaml'),
     'Admins only. Edit cart for libraries sent over from Manage Libraries. Back now returns to your search without a reload. Paste together with scrManageLibraries v2.13.',
     None),
]

for name, ver, y, _, _ in SCREENS:
    assert y.startswith('Screens:\n  %s:\n' % name), (name, y[:60])


def evidence(*paths):
    # real time of the last git commit that touched one of these files, ignoring restyle and stamp commits
    import datetime
    best = ''
    for pth in paths:
        r = subprocess.run(['git', 'log', '-1', '--format=%cI', '-i', '--invert-grep', '--grep=facelift', '--grep=snapshot',
                            '--grep=stamp', '--grep=pill', '--', pth], capture_output=True, text=True).stdout.strip()
        if r:
            r = datetime.datetime.fromisoformat(r).astimezone(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
            best = max(best, r)
    return best


def card(label, body, kind='text', iso=''):
    tb = '<span>%s</span>' % label
    if iso:
        tb = '<div class="code-meta"><span>%s</span><span class="code-stamp" data-updated="%s">Code last changed</span></div>' % (label, iso)
    return ('        <div class="code-card" data-kind="%s">\n'
            '          <div class="code-toolbar">%s<button type="button" onclick="copyCode(this)">Copy</button></div>\n'
            '          <details><summary>Show code</summary><pre>%s</pre></details>\n'
            '        </div>\n') % (kind, tb, esc(body))


EVID = {
    'scrFilePlan': ['docs/downloads/scrFilePlan-v2.14.yaml'],
    'scrAdminCreateLibrary': ['docs/downloads/scrAdminCreateLibrary-v2.3.yaml'],
    'scrManageLibraries': ['docs/downloads/scrManageLibraries-v2.14.yaml'],
    'scrGroupSearch': ['docs/screens/scrGroupSearch.html'],
    'scrEditLibraries': ['docs/downloads/scrEditLibraries-v2.5.yaml'],
}


def screen_block(name, ver, y, what, needs):
    s = '        <h3>%s <span class="ver">%s</span></h3>\n        <p>%s</p>\n' % (name, ver, what)
    if needs:
        s += '        <p><strong>Needs first:</strong> %s</p>\n' % needs
    s += card('%s %s' % (name, ver), y, kind='yaml', iso=evidence(*EVID[name]))
    return s


screens_html = ''.join(screen_block(*x) for x in SCREENS)

FORMULA = '=IF(ISBLANK([SubTeam]),"zzz Other",[SubTeam])'
json_main = read('docs/downloads/team-view-v7.json').strip()
json_safe = read('docs/downloads/team-view-v7-safe.json').strip()
onstart = keep('docs/downloads/App.OnStart-v3.18.txt', onstart_from_head)

FLOWS = [
    ('Create Library (App)', 'CreateLibrary_MultiSite_flow_import.zip', 'Creates a library and registers it. Run by the Create Library screen.', 'Update'),
    ('FP - Backfill File Plan', 'BackfillFilePlan_MultiSite_flow_import.zip', 'One-off scan that registers libraries not yet in the File Plan.', 'Update'),
    ('FP - Rebuild Permission Index', 'RebuildPermissionIndex_MultiSite_flow_import.zip', 'Rebuilds the list that Group Search reads (about 2 minutes).', 'Update'),
    ('FP - Rebuild Library Stats', 'RebuildLibraryStats_FileCounts_flow_import.zip', 'Saves each library\'s creation date and file count for Manage Libraries.', 'Update'),
    ('FP-DeleteLibraries(App)', 'DeleteLibraries_SchemaFix_flow_import.zip', 'Deletes libraries chosen on Manage Libraries.', 'Update'),
    ('Manage Library Permissions', 'ManageLibraryPermissions_flow_import.zip', 'Lists, adds or removes a group on a library.', 'Update'),
    ('FP-RenameLibrary(App)', 'RenameLibrary_flow_import.zip', 'Renames a library\'s web address. Run by Rename URL on Manage Libraries.', 'Create as new'),
    ('FP-RenameLibraryTitle(App)', 'RenameLibraryTitle_flow_import.zip', 'Renames a library\'s display name in SharePoint (the web address stays). Run by Rename name on Manage Libraries.', 'Create as new'),
    ('FP-EmailLibraryCsv(App)', 'EmailLibraryCsv_flow_import.zip', 'Emails the library list as a CSV. Needs your Office 365 Outlook connection.', 'Create as new'),
]
GH = 'https://github.com/PhadeDev/library-file-plan-manager/raw/main/flows/'
def flow_date(z):
    # date of the last git commit that touched the flow zip, as DD/MM/YYYY
    import datetime
    r = subprocess.run(['git', 'log', '-1', '--format=%cI', '--', 'flows/' + z], capture_output=True, text=True).stdout.strip()
    return datetime.datetime.fromisoformat(r).astimezone(datetime.timezone.utc).strftime('%d/%m/%Y') if r else ''


flow_rows = ''.join(
    '          <tr><td><strong>%s</strong></td><td>%s</td><td><a href="%s%s">%s</a></td><td>%s</td><td>%s</td></tr>\n' % (n, flow_date(z), GH, z, z, w, m)
    for n, z, w, m in FLOWS)

LFP = [
    ('Title', 'Single line of text', 'Built in. The flow writes the library display name here.'),
    ('LibraryUrl', 'Single line of text', 'The library\'s server-relative web address.'),
    ('Team', 'Choice', 'Your team names. Do not allow fill-in values.'),
    ('SubTeam', 'Choice', 'Optional. Allow fill-in values.'),
    ('PrettyName', 'Single line of text', 'Optional display name. Not DisplayName: SharePoint drops writes to that name.'),
    ('SiteUrl', 'Single line of text', 'Which site the library is on.'),
    ('SortOrder', 'Number', 'Optional.'),
    ('IsLimited', 'Yes/No', 'True for Limited libraries.'),
    ('LibraryCreated', 'Date and Time', 'The library\'s real creation date.'),
    ('LibraryItemCount', 'Number', 'Item count from the last stats scan.'),
    ('LibraryFileCount', 'Number', 'Zero decimal places, no default value. Leave existing rows blank: blank means not checked.'),
    ('SubTeamSort', 'Calculated', 'Only for the Team page view (section 2).'),
]
PI = [
    ('Title', 'Single line of text', 'Built in. Same value as GroupName.'),
    ('LibraryUrl', 'Single line of text', 'Joins to LibraryFilePlan.LibraryUrl.'),
    ('LibraryTitle', 'Single line of text', 'Library display name.'),
    ('GroupName', 'Single line of text', 'The SG_ or DG_ group, or user.'),
    ('PrincipalType', 'Single line of text', 'SharePoint Group, Security Group or User.'),
    ('PermissionLevel', 'Single line of text', 'For example Full Control, Contribute, Read.'),
    ('NestedUnderGroup', 'Single line of text', 'Blank if granted directly.'),
    ('LibraryId', 'Single line of text', 'The library\'s list ID (GUID).'),
    ('SiteUrl', 'Single line of text', 'Which site the library is on.'),
]


def table(rows):
    return ('        <table>\n          <tr><th>Column name</th><th>Type</th><th>Notes</th></tr>\n' +
            ''.join('          <tr><td><code>%s</code></td><td>%s</td><td>%s</td></tr>\n' % r for r in rows) +
            '        </table>\n')


PAGE = '''<!DOCTYPE html>
<html lang="en-GB">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Library &amp; File Plan Manager — PowerApps</title>
  <script src="https://powerapps.pages.dev/assets/theme.js"></script>
<link rel="stylesheet" href="https://powerapps.pages.dev/assets/site.css">
  <style>
    .guide .code-card details summary { cursor: pointer; padding: 12px 16px; color: var(--code-summary); font-size: 1.05rem; font-weight: 600; }
    .guide .code-card details[open] summary { border-bottom: 1px solid rgba(255, 255, 255, .25); }
    .guide .code-card details pre { max-height: 440px; }
    .guide .ver { font-size: .85em; font-weight: 600; color: var(--muted); margin-left: 8px; }
  </style>
</head>
<body class="guide">
<a class="skip" href="#main">Skip to the content</a>
  <div class="shell">
    <aside>
      <h2>Library &amp; File Plan Manager</h2>
      <p>v6.0 build guide.</p>
      <nav>
        <a href="https://powerapps.pages.dev/">&larr; Guide library</a>
        <a href="yaml.html" style="font-weight:800;">📋 Screen YAML Vault</a>
        <a href="#screens">1. Paste the screens</a>
        <a href="#team-view">2. Team page view (test)</a>
        <a href="#flows">3. Import the flows</a>
        <a href="#lists">4. SharePoint lists and columns</a>
        <a href="#app">5. Data connections and App.OnStart</a>
      </nav>
    </aside>

    <main id="main">
      <div class="topline">
        <span class="pill">v6.0</span>
        <span class="pill" data-pill-updated="2026-01-01T00:00:00Z" data-git="@app:library-file-plan-manager:docs"></span>
        <a class="pill" href="yaml.html" style="text-decoration:none;">📋 Screen YAML Vault →</a>
      </div>
      <h1>Library &amp; File Plan Manager</h1>
      <p class="lead">Everything to paste, import or create. Click <strong>Copy</strong>, then paste. Open <strong>Show code</strong> only if you want to read it.</p>

      <section id="screens">
        <h2>1. Paste the screens</h2>
        <p>In Power Apps Studio: delete the old screen, click <strong>Copy</strong> below, then paste into the Tree view. The screen comes back with its name.</p>
%(screens)s      </section>

      <section id="team-view">
        <h2>2. Team page view (test)</h2>
        <p>A list view on <code>LibraryFilePlan</code> that shows one team as green sub-team bars with a link row per library. Limited libraries are grey with a padlock. The whole library line is one link: a click anywhere on it opens the library in the same tab. Try it on a new test page first.</p>
        <ol>
          <li>Open <code>LibraryFilePlan</code> on <code>https://modgovuk.sharepoint.com/teams/1598</code>, then cog &rarr; <strong>List settings</strong> &rarr; <strong>Create column</strong>. Name <code>SubTeamSort</code>, type <strong>Calculated</strong>, returns <strong>Single line of text</strong>, untick <em>Add to default view</em>, and use this formula:
%(formula)s          </li>
          <li>On the list, view menu &rarr; <strong>Save view as</strong> &rarr; <code>Team 04 Training (test)</code>.</li>
          <li>View menu &rarr; <strong>Edit current view</strong>. Columns: tick only <code>Title</code>, <code>PrettyName</code>, <code>LibraryUrl</code>, <code>IsLimited</code>, <code>SubTeamSort</code>. Leave <code>Team</code> and <code>SubTeam</code> unticked: the filter and the grouping still work, and every extra ticked column makes the list about 192px wider, which breaks narrow web parts. Sort by <code>PrettyName</code> ascending (A to Z), because that is the name shown on each row. A row with a blank PrettyName shows its Title but sorts to the top, so fill those in. Filter: <code>Team</code> equals the Team 04 choice. Group by <code>SubTeamSort</code> ascending. Item limit 200. OK.</li>
          <li>View menu &rarr; <strong>Format current view</strong> &rarr; <strong>Advanced mode</strong>. Select all, paste the main JSON, <strong>Save</strong>. If it shows an error or the green headers look wrong, use the rows-only JSON instead. Row width is <code>1020px</code> in the JSON: raise it for a wide web part, lower it for a narrow one.
%(json_main)s%(json_safe)s          </li>
          <li>On a new test page, add a <strong>List</strong> web part, choose <code>LibraryFilePlan</code>, pick the test view, and publish.</li>
          <li>For the other teams, make one view per team with the same settings and paste the same JSON, changing only the Team filter.</li>
        </ol>
      </section>

      <section id="flows">
        <h2>3. Import the flows</h2>
        <p>Power Automate &rarr; <strong>My flows</strong> &rarr; <strong>Import</strong> &rarr; <strong>Import Package (Legacy)</strong>. Choose the mode in the last column, pick your connection, import, and make sure the flow is turned on. Then in Studio, Data pane, refresh or add the flow. You only need to import a flow whose Updated date is newer than the last time you imported it.</p>
        <table>
          <tr><th>Flow</th><th>Updated</th><th>Zip</th><th>What it does</th><th>Import as</th></tr>
%(flows)s        </table>
      </section>

      <section id="lists">
        <h2>4. SharePoint lists and columns</h2>
        <p>Both lists are on the main site, <code>https://modgovuk.sharepoint.com/teams/1598</code>. Column names exactly as shown, no spaces, none required. To start from scratch, download <a href="lists/LibraryFilePlan_list_template.csv">LibraryFilePlan_list_template.csv</a> or <a href="lists/PermissionIndex_list_template.csv">PermissionIndex_list_template.csv</a> and use Site contents &rarr; New &rarr; List &rarr; From CSV. Add <code>LibraryFileCount</code> by hand if it is missing.</p>
        <h3>LibraryFilePlan</h3>
%(lfp)s        <h3>PermissionIndex</h3>
%(pi)s      </section>

      <section id="app">
        <h2>5. Data connections and App.OnStart</h2>
        <ol>
          <li>In Studio, Data pane &rarr; <strong>Add data</strong>. Add the SharePoint lists <code>LibraryFilePlan</code> and <code>PermissionIndex</code> from the main site, and these flows: <code>Create Library (App)</code>, <code>FP - Rebuild Permission Index</code>, <code>Manage Library Permissions</code>, <code>FP-DeleteLibraries(App)</code>, <code>FP-RenameLibrary(App)</code>, <code>FP-EmailLibraryCsv(App)</code>.</li>
          <li>Select the <strong>App</strong> object (top of the Tree view), open <strong>OnStart</strong>, select all, and paste this:
%(onstart)s          </li>
        </ol>
      </section>
    </main>
  </div>

<script>
async function copyCode(btn) {
  var card = btn.closest('.code-card');
  var pre = card.querySelector('pre');
  var text = pre.textContent;
  var orig = btn.getAttribute('data-label') || btn.textContent;
  btn.setAttribute('data-label', orig);
  function done(ok, msg) {
    btn.textContent = msg;
    btn.classList.toggle('copied', ok);
    setTimeout(function () { btn.textContent = orig; btn.classList.remove('copied'); }, 2800);
  }
  if (card.getAttribute('data-kind') === 'yaml') {
    if (text.indexOf('Screens:') !== 0) { done(false, 'Not copied: code looks wrong'); return; }
    text = text.replace(/\\r?\\n/g, '\\r\\n');
  }
  try {
    if (navigator.clipboard && window.isSecureContext) {
      await navigator.clipboard.writeText(text);
      done(true, 'Copied \\u2713');
      return;
    }
    throw new Error('no clipboard API');
  } catch (e) {
    try {
      var ta = document.createElement('textarea');
      ta.value = text;
      ta.style.position = 'fixed';
      ta.style.opacity = '0';
      document.body.appendChild(ta);
      ta.focus();
      ta.select();
      var ok = document.execCommand('copy');
      document.body.removeChild(ta);
      if (ok) { done(true, 'Copied \\u2713'); return; }
      throw new Error('execCommand failed');
    } catch (e2) {
      var d = card.querySelector('details');
      if (d) { d.open = true; }
      var range = document.createRange();
      range.selectNodeContents(pre);
      var sel = window.getSelection();
      sel.removeAllRanges();
      sel.addRange(range);
      done(false, 'Select the code, then Ctrl+C');
    }
  }
}
</script>
  <script src="https://powerapps.pages.dev/assets/pills.js"></script>
<script src="https://powerapps.pages.dev/assets/stamps.js"></script>
<script src="https://powerapps.pages.dev/assets/guide.js"></script>
</body>
</html>
'''

out = PAGE % {
    'screens': screens_html,
    'formula': card('Calculated column formula', FORMULA, iso=evidence('docs/downloads/team-view-v7.json')),
    'json_main': card('team-view-v7.json (main, with green headers)', json_main, iso=evidence('docs/downloads/team-view-v7.json')),
    'json_safe': card('team-view-v7-safe.json (rows only)', json_safe, iso=evidence('docs/downloads/team-view-v7-safe.json')),
    'flows': flow_rows,
    'lfp': table(LFP),
    'pi': table(PI),
    'onstart': card('App.OnStart v3.18', onstart, iso='2026-09-30T15:30:00Z'),
}
# the JS above uses literal % only inside strings already escaped for %-formatting? guard:
io.open('docs/index.html', 'w', encoding='utf-8', newline='').write(out)
print('written', len(out), 'chars;', out.count('class="code-card"'), 'cards')
