import io

p = 'docs/index.html'
raw = io.open(p, encoding='utf-8', newline='').read()
nl = '\r\n' if '\r\n' in raw else '\n'
t = raw.replace('\r\n', '\n')


def rep(old, new_, count=1):
    global t
    assert t.count(old) == count, (old[:90], t.count(old))
    t = t.replace(old, new_)

# every link to the Create Library copy page now points at v2.3
t = t.replace('screens/scrAdminCreateLibrary-v2.2.html?v=2.2', 'screens/scrAdminCreateLibrary-v2.3.html?v=2.3')
rep('<strong>Create Library v2.2 copy page</strong>', '<strong>Create Library v2.3 copy page</strong>')
rep('<strong>Open the v2.2 full-screen copy page</strong></a>, copy its YAML, delete <code>scrAdminCreateLibrary</code>', '<strong>Open the v2.3 full-screen copy page</strong></a>, copy its YAML, delete <code>scrAdminCreateLibrary</code>')
rep('>Create Library wizard (v2.2)</a>', '>Create Library wizard (v2.3)</a>')
rep('Create Library, rebuilt as a three-step wizard (v2.2)', 'Create Library, rebuilt as a three-step wizard (v2.3)')
rep('Latest fixes (03/12/2026): two screens to repaste', 'Latest fixes (03/12/2026 and 04/12/2026): two screens to repaste')

rep('        </ol>\n        <h3>Apply it</h3>\n        <ol>\n          <li><a href="screens/scrAdminCreateLibrary-v2.3.html?v=2.3"><strong>Create Library v2.3 copy page</strong></a>',
    '          <li><strong>Helper text fits its boxes (v2.3).</strong> The explanation text under the Create Library fields was too big for the narrow Sub-Team and Extra prefix columns and for several other boxes, and a repaste put it back to its original size each time. The two narrow columns are now 10-point with shorter wording, every other explanation is 11-point in a slightly taller box, and the longest ones (web address, Limited, Permission Index) were trimmed to fit. Your own size-9 edits will be replaced by this, so you should not need to repeat them.</li>\n        </ol>\n        <h3>Apply it</h3>\n        <ol>\n          <li><a href="screens/scrAdminCreateLibrary-v2.3.html?v=2.3"><strong>Create Library v2.3 copy page</strong></a>')

i = t.index('<a class="link-card" href="screens/scrAdminCreateLibrary-v2.3.html?v=2.3">')
j = t.index('<span class="ver">', i)
k = t.index('</span>', j) + len('</span>')
t = t[:j] + '<span class="ver">v2.3 &mdash; 04 Dec 2026 &mdash; helper text resized to fit its boxes; draft, not yet pasted (v2.2: remembers progress and adds the LTD suffixes)</span>' + t[k:]

rep('<p>v5.14 build guide. Latest fixes: wizard memory, LTD suffixes, File Plan order.</p>', '<p>v5.15 build guide. Latest fixes: wizard memory, LTD suffixes, File Plan order, helper text size.</p>')
rep('<span class="pill">v5.14</span>', '<span class="pill">v5.15</span>')

io.open(p, 'w', encoding='utf-8', newline='').write(t.replace('\n', nl))
print('guide ok; sections', t.count('<section'), t.count('</section>'))
