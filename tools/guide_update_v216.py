import io
import html

p = 'docs/index.html'
raw = io.open(p, encoding='utf-8', newline='').read()
nl = '\r\n' if '\r\n' in raw else '\n'
t = raw.replace('\r\n', '\n')


def rep(old, new_, count=1):
    global t
    assert t.count(old) == count, (old[:90], t.count(old))
    t = t.replace(old, new_)


def rd(name):
    return html.escape(io.open('docs/downloads/' + name, encoding='utf-8').read().replace('\r\n', '\n').strip(), quote=False)


def card(title, stamp, body):
    return ('        <div class="code-card">\n'
            '          <div class="code-toolbar"><div class="code-meta"><span>%s</span><span class="code-stamp">%s</span></div><button onclick="copyCode(this)">Copy</button></div>\n'
            '          <pre>%s</pre>\n'
            '        </div>\n') % (title, stamp, body)


section = '''      <section id="team-page-view">
        <h2>Team pages built from the File Plan list (SharePoint JSON view, test version)</h2>
        <p>Instead of hand-building an accordion for every library on each team page, a team page can show a <strong>List web part</strong> on <code>LibraryFilePlan</code> using a view with a JSON layout. Each sub-team becomes a green collapsible bar and each library becomes one clickable row. Add, rename or delete a library with the File Plan app and the page updates itself, because the app and its flows already keep the list correct. You build each team page once.</p>
        <div class="callout warn"><strong>Not yet tried on the live site.</strong> Everything here is a first draft, built from the documented JSON schema and your own tests with the contacts list. It only adds a <strong>column</strong> and a <strong>view</strong> to the list. It changes no data and the Power Apps app does not use either, so it is safe to try and easy to delete. Work on a <strong>test page</strong> first, not a live team page.</div>

        <h3>What it does and does not do</h3>
        <ul>
          <li>Each library is one row. Clicking it opens the library <strong>in the same tab</strong>, so the browser Back button works.</li>
          <li>Limited libraries stay visible, in <strong>grey with a padlock and a &ldquo;Limited access&rdquo; tag</strong>. People without access who click one get SharePoint&rsquo;s normal access denied page. The link cannot be hidden from them.</li>
          <li>Sub-teams sit at the top in alphabetical order. Libraries with no sub-team are collected at the bottom under <strong>Other libraries</strong>, until you and your boss have tidied the File Plan.</li>
          <li>The library itself cannot be shown inside the page. A view cannot hold a document library, only link to it.</li>
        </ul>

        <h3>Part 1. Add one column to <code>LibraryFilePlan</code></h3>
        <p>This is the only new column. It gives every library a value to group by, with &ldquo;zzz Other&rdquo; standing in for a blank sub-team so those libraries sort to the bottom (SharePoint puts blanks first otherwise). People never see &ldquo;zzz Other&rdquo;, the view shows <em>Other libraries</em> instead.</p>
        <ol>
          <li>Open the list: <code>https://modgovuk.sharepoint.com/teams/1598</code> &rarr; Site contents &rarr; <strong>LibraryFilePlan</strong>.</li>
          <li>Cog (top right) &rarr; <strong>List settings</strong>. Scroll to <strong>Columns</strong> and click <strong>Create column</strong>.</li>
          <li>Column name: <code>SubTeamSort</code> (exactly that, no spaces, so the internal name matches the JSON). Type: <strong>Calculated (calculation based on other columns)</strong>.</li>
          <li>Formula (copy it exactly):
            <div class="code-card">
              <div class="code-toolbar"><div class="code-meta"><span>Calculated column formula</span></div><button onclick="copyCode(this)">Copy</button></div>
              <pre>=IF(ISBLANK([SubTeam]),"zzz Other",[SubTeam])</pre>
            </div>
          </li>
          <li>The data type returned from this formula: <strong>Single line of text</strong>.</li>
          <li><strong>Untick</strong> &ldquo;Add to default view&rdquo;. Click <strong>OK</strong>.</li>
          <li>Check: open the list and edit the All items view (or add the column temporarily). Libraries with a sub-team show that sub-team name. Libraries with none show <code>zzz Other</code>.</li>
        </ol>
        <div class="callout warn"><strong>If SharePoint says the formula is not valid:</strong> inside the square brackets it needs the column&rsquo;s <em>display name</em> as shown in List settings. If the Sub-Team column is shown there as <code>Sub Team</code> (with a space), use <code>[Sub Team]</code>. If it still refuses, try <code>=IF([SubTeam]="","zzz Other",[SubTeam])</code>, and if that fails too, tell me the exact message. If List settings shows Sub-Team allows <strong>multiple selections</strong>, stop: a calculated column cannot use it, and I need to change the approach. The app reads it as a single value, so I expect it is not.</div>

        <h3>Part 2. Make a test view</h3>
        <ol>
          <li>On the list, open the view menu (it says <strong>All items</strong>) &rarr; <strong>Save view as</strong> &rarr; name it <code>Team 04 Training (test)</code> &rarr; Save.</li>
          <li>View menu &rarr; <strong>Edit current view</strong>. This opens the settings page. Set these:
            <ul>
              <li><strong>Columns:</strong> tick only <code>Title</code>, <code>PrettyName</code>, <code>LibraryUrl</code>, <code>IsLimited</code>, <code>Team</code>, <code>SubTeam</code> and <code>SubTeamSort</code>. The JSON can only read columns that are ticked in the view. Untick the rest. The column order does not matter.</li>
              <li><strong>Sort:</strong> first sort by <code>Title</code>, ascending. (This is the library&rsquo;s file plan name, so the order follows the file plan numbers.)</li>
              <li><strong>Filter:</strong> show items only when <code>Team</code> is equal to the Team 04 choice, exactly as it is spelled in the list.</li>
              <li><strong>Group By:</strong> first group by <code>SubTeamSort</code>, <strong>ascending</strong>. Show groups: <strong>Expanded</strong> for the test. Number of groups to display per page: leave the default.</li>
              <li><strong>Item Limit:</strong> number of items to display in a batch: <code>200</code>. Leave &ldquo;Limit the total number of items returned&rdquo; unticked.</li>
            </ul>
            Click <strong>OK</strong>.
          </li>
          <li>Back on the list: view menu &rarr; <strong>Format current view</strong> &rarr; <strong>Advanced mode</strong>. Select everything in the box, delete it, then paste the JSON from Part 3. Click <strong>Preview</strong>, then <strong>Save</strong>.</li>
        </ol>

        <h3>Part 3. The JSON</h3>
        <p><strong>Use the main version first.</strong> It also turns the group headers green and shows a count. Group header formatting is only partly documented by Microsoft, so if the main version shows an error, or the headers look wrong, paste the <em>rows only</em> version instead (the sub-team headers are then SharePoint&rsquo;s plain ones) and tell me what you saw.</p>
        <p>Downloads: <a href="downloads/team-view-v2.json">team-view-v2.json</a> and <a href="downloads/team-view-v2-safe.json">team-view-v2-safe.json</a>.</p>
''' + card('team-view-v2.json (main)', 'Draft 04/12/2026', rd('team-view-v2.json')) + '''        <p>Rows only, no group header styling:</p>
''' + card('team-view-v2-safe.json (rows only)', 'Draft 04/12/2026', rd('team-view-v2-safe.json')) + '''
        <h3>What you should see</h3>
        <ol>
          <li>One green bar per sub-team, showing its name and the number of libraries, with <strong>Other libraries</strong> last.</li>
          <li>Under each bar, one row per library: white with a purple edge and a library icon, or <strong>grey with a padlock and &ldquo;Limited access&rdquo;</strong>.</li>
          <li>The bar collapses and expands when clicked.</li>
          <li>Clicking a row opens that library in the same tab, and Back returns to the list.</li>
        </ol>
        <div class="callout warn"><strong>Things I could not prove from here, so look for them:</strong> (1) whether the Limited libraries really show grey. If none do, the Yes/No column is returning something I did not expect, and it is a one-line change. (2) Whether the green header and its collapse arrow both work. (3) Whether the library row names look right: they use the pretty name, or the technical name if there is none. Send a screenshot of whatever looks off.</div>

        <h3>Part 4. Show it on a team page</h3>
        <ol>
          <li>Make a <strong>new test page</strong> (Site Pages &rarr; New &rarr; Site page), so the live team page is untouched.</li>
          <li>Add a <strong>List</strong> web part and choose <strong>LibraryFilePlan</strong>. In its edit panel, pick the view <code>Team 04 Training (test)</code>.</li>
          <li>Turn off anything you do not want people to see, such as the command bar or the &ldquo;New&rdquo; button, and the web part title if you like. The exact option names in the edit panel vary a little, so tell me if you cannot find them.</li>
          <li>Publish the test page and check it on a normal-width screen and on a phone.</li>
        </ol>

        <h3>Part 5. The other thirteen teams</h3>
        <p>When you are happy: make one view per team (Team 01 to Team 14) the same way, changing only the <strong>Filter</strong> to that team, and paste the same JSON into each. &ldquo;Save view as&rdquo; from the finished test view may copy the JSON across, which is worth checking, but if it does not, paste it again. Then each team page gets the same List web part pointing at its own view. Put the test view on your own test page only until then.</p>

        <h3>Good to know</h3>
        <ul>
          <li><strong>The filter is a layout choice, not security.</strong> Anyone who can read the File Plan list could open another team&rsquo;s view. That list is already visible to them in the app.</li>
          <li><strong>Order:</strong> sub-teams are in alphabetical order. If you want a custom order, put a number at the front of the sub-team names, for example <code>1 Training Wing</code>. Libraries within a sub-team follow the file plan name.</li>
          <li><strong>Renames and deletes:</strong> the Rename button on Manage Libraries updates the web address stored in the list, so the links follow. Deleting a library with the delete flow removes its row, so it drops off the page.</li>
          <li><strong>Libraries with no list row</strong> (never added to the File Plan) will not appear. Registering them in the app adds them.</li>
        </ul>
      </section>

'''

rep('      <section id="create-wizard">', section + '      <section id="create-wizard">')
rep('        <a href="#create-wizard" style="font-weight:800;color:var(--go);">Create Library wizard (v2.3)</a>',
    '        <a href="#team-page-view" style="font-weight:800;color:var(--go);">Team page view (SharePoint JSON, test)</a>\n        <a href="#create-wizard" style="font-weight:800;color:var(--go);">Create Library wizard (v2.3)</a>')
rep('<p>v5.15 build guide. Latest fixes: wizard memory, LTD suffixes, File Plan order, helper text size.</p>',
    '<p>v5.16 build guide. New: team pages built from the File Plan list (JSON view, test).</p>')
rep('<span class="pill">v5.15</span>', '<span class="pill">v5.16</span>')

io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', nl))
print('guide ok; sections', t.count('<section'), t.count('</section>'), 'pre', t.count('<pre'), t.count('</pre>'))
