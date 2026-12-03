import io

p = 'docs/index.html'
raw = io.open(p, encoding='utf-8', newline='').read()
nl = '\r\n' if '\r\n' in raw else '\n'
t = raw.replace('\r\n', '\n')


def replace_section(sec_id, new_html):
    global t
    s = t.index('      <section id="%s">' % sec_id)
    e = t.index('      </section>', s) + len('      </section>')
    t = t[:s] + new_html + t[e:]


def rep(old, new_, count=1):
    global t
    assert t.count(old) == count, (old[:90], t.count(old))
    t = t.replace(old, new_)

latest = '''      <section id="latest-fixes">
        <h2>Latest fixes (03/12/2026): two screens to repaste</h2>
        <ol>
          <li><strong>Create Library now remembers where you were.</strong> If you click File Plan, Group Search or any other button across the top while filling in a library, then come back, your answers and the step you were on are still there. Before, opening the screen wiped them.</li>
          <li><strong>Limited libraries always get the suffixes.</strong> When the Limited switch is on, <code>(LTD)</code> is added to the end of the library name and <code>_LTD</code> to the end of its web address automatically (for example <code>14_Information Testing (LTD)</code> and <code>14_Information_Testing_LTD</code>). It will not add them twice if you already typed them. The preview on step 2, the review box on step 3 and the waiting list all show the final names. If the suffix would push the web address past 100 characters, Add to list is switched off with a message.</li>
          <li><strong>File Plan keeps its order when you press Refresh.</strong> Sub-groups stay at the top and loose libraries (not in a sub-group) stay at the bottom. The cause was a mismatch: the app sorted loose libraries last when it started, but the File Plan screen's own rebuild (used by Refresh, and also by search and clearing the search) sorted them first. All three places now agree.</li>
        </ol>
        <h3>Apply it</h3>
        <ol>
          <li><a href="screens/scrAdminCreateLibrary-v2.2.html?v=2.2"><strong>Create Library v2.2 copy page</strong></a>: copy the YAML, delete <code>scrAdminCreateLibrary</code>, paste the whole copied YAML.</li>
          <li><a href="screens/scrFilePlan-v2.13.html?v=2.13"><strong>File Plan v2.13 copy page</strong></a>: copy the YAML, delete <code>scrFilePlan</code>, paste the whole copied YAML.</li>
          <li>No flows, data sources or App.OnStart changes are needed.</li>
        </ol>
        <div class="callout warn"><strong>Not yet run by you:</strong> both screens pass the real Microsoft parser and the formula checks, and the File Plan change is exactly three changed lines against the version you pasted. Please test by (a) starting a library, clicking File Plan, then coming back; (b) switching Limited on and checking the preview and review show (LTD) and _LTD; (c) opening File Plan, expanding a team, pressing Refresh, and checking the order stays the same. Tell me if any of them still misbehaves.</div>
      </section>

'''
rep('      <section id="create-wizard">', latest + '      <section id="create-wizard">')
rep('<a href="#create-wizard" style="font-weight:800;color:var(--go);">Create Library wizard (v2.1)</a>', '<a href="#latest-fixes" style="font-weight:800;color:var(--go);">Latest fixes (03/12/2026)</a>\n        <a href="#create-wizard" style="font-weight:800;color:var(--go);">Create Library wizard (v2.2)</a>')

wizard = '''      <section id="create-wizard">
        <h2>Create Library, rebuilt as a three-step wizard (v2.2)</h2>
        <p>The old Create Library screen put every box on one page, so it was hard to see what each one was for. The wizard asks for one thing at a time, with plain-English help text printed under every box (not hidden in tooltips), and a live preview of exactly what will be created. It remembers your progress if you leave the screen and come back.</p>
        <ol>
          <li><strong>Where it belongs:</strong> nothing is selected to start with. You pick <em>Create a new library</em> or <em>Add one that already exists</em>, and only then does the rest of the form appear: the Team, an optional Sub-Team and an optional Extra prefix, each with a short explanation and a line showing how the name and web address will start.</li>
          <li><strong>Name it:</strong> type the library name once. The <strong>web address name</strong> is filled in for you in its own box, for example <code>14_Information_Testing</code>, and you can edit it straight away, for example to <code>14_InfoTest</code>. A preview card shows the name people will see and the full web address.</li>
          <li><strong>Options and review:</strong> the Limited switch (which adds <code>(LTD)</code> to the name and <code>_LTD</code> to the web address for you) and optional category choices, each explained, then a review box before you press <strong>Add to list</strong>.</li>
        </ol>
        <p>The list of libraries waiting to be created is on the right, with <strong>Create</strong> underneath it. Nothing is created until you press Create. At the bottom of that panel, the <strong>Permission Index</strong> button has a plain explanation: Group Search reads a saved list of who can access each Limited library, the button rebuilds that list from SharePoint (about two minutes, in the background), and you press it after creating a Limited library or after changing who has access to one.</p>
        <div class="callout ok"><strong>Same behaviour underneath:</strong> it uses the same <strong>Create Library (App)</strong> flow as before and sends it the same details, so no flow change or re-import is needed. The name and web address still start with the team number and the optional extra prefix (for example Team 04 with extra prefix 04_03 gives 04_04_03_...).</div>
        <h3>Apply it</h3>
        <ol>
          <li><a href="screens/scrAdminCreateLibrary-v2.2.html?v=2.2"><strong>Open the v2.2 full-screen copy page</strong></a>, copy its YAML, delete <code>scrAdminCreateLibrary</code>, then paste the whole copied YAML as you normally do. No App.OnStart change and nothing to add in the Data pane.</li>
          <li>Open Create Library and try it with a <strong>test library</strong> from start to finish, including with the Limited switch on. Check the preview shows the name and web address you expect before pressing Create.</li>
        </ol>
      </section>'''
replace_section('create-wizard', wizard)

# gallery cards: Create Library
i = t.index('<a class="link-card" href="screens/scrAdminCreateLibrary-v2.1.html?v=2.1">')
j = t.index('</a>', i) + 4
card = '''<a class="link-card" href="screens/scrAdminCreateLibrary-v2.2.html?v=2.2">
            <div><span class="pill">Screen 2</span><strong style="margin-top:8px;display:block">scrAdminCreateLibrary</strong>
              <p>Restricted to the admin email list. A three-step wizard (Where it belongs, Name it, Options and review) with visible plain-English help text under every box and a live preview. Nothing is selected at the start: you choose between creating a new library and adding an existing one, and the form appears. You type the library name once and the web address name is filled in for you, ready to edit. Libraries wait in a list on the right and are created together with one button. The Permission Index button has a plain explanation of what it does and when to press it. v2.2: it remembers your answers and step if you leave the screen and come back, and the Limited switch adds (LTD) to the name and _LTD to the web address automatically. Same Create Library (App) flow underneath, so no flow change.</p>
              <span class="ver">v2.2 &mdash; 03 Dec 2026 &mdash; draft, not yet pasted (v2.1 pasted by you)</span></div>
            <div class="open">Copy YAML &rarr;</div>
          </a>'''
t = t[:i] + card + t[j:]

# gallery card: File Plan
i = t.index('<a class="link-card" href="screens/scrFilePlan.html?v=2.12">')
j = t.index('</a>', i) + 4
old_card = t[i:j]
assert 'scrFilePlan' in old_card
card2 = '''<a class="link-card" href="screens/scrFilePlan-v2.13.html?v=2.13">
            <div><span class="pill">Screen 1</span><strong style="margin-top:8px;display:block">scrFilePlan</strong>
              <p>Read-only browse screen &mdash; search box, Team &rarr; SubTeam &rarr; Library collapsible accordion, Open and icon-only Copy buttons per library, small padlock icon + red/salmon row tint on Limited libraries, an admin-only <strong>Refresh</strong> button, and a <strong>Manage Libraries</strong> button on the nav bar. v2.13 fixes the ordering: sub-groups stay at the top and loose libraries stay at the bottom after pressing Refresh (and after searching or clearing the search). Previously Refresh put loose libraries first.</p>
              <span class="ver">v2.13 &mdash; 03 Dec 2026 &mdash; draft, not yet pasted (v2.12 pasted by you)</span></div>
            <div class="open">Copy YAML &rarr;</div>
          </a>'''
t = t[:i] + card2 + t[j:]

rep('<p>v5.13 build guide. Create Library wizard and rename from the app.</p>', '<p>v5.14 build guide. Latest fixes: wizard memory, LTD suffixes, File Plan order.</p>')
rep('<span class="pill">v5.13</span>', '<span class="pill">v5.14</span>')

io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', nl))
print('guide ok; sections', t.count('<section'), t.count('</section>'))
