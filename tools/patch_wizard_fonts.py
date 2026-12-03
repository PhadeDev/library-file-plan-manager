import io

p = 'tools/build_create_wizard.py'
s = io.open(p, encoding='utf-8', newline='').read().replace('\r\n', '\n')


def rep(old, new, count=1):
    global s
    assert s.count(old) == count, (old[:100], s.count(old))
    s = s.replace(old, new)

# default helper size 11 instead of 12
rep("def label(name, text, x, y, w, h, size=12, color=GREY", "def label(name, text, x, y, w, h, size=11, color=GREY")
rep(", 32, 120, 1100, 24, color=MUTED, visible=ADMIN))", ", 32, 120, 1100, 24, size=12, color=MUTED, visible=ADMIN))")

rep("IX, 362, IW, 24, size=13, color=PURPLE", "IX, 362, IW, 26, size=13, color=PURPLE")
rep("IX, 384, IW, 36, visible=S1F))", "IX, 384, IW, 38, visible=S1F))")

# the two narrow columns: shorter text, 10 point
rep("""'="A grouping inside the team, such as Training Wing, used only to keep the File Plan tidy. It does not change the web address. Leave blank if unsure."', IX, 504, 328, 56, visible=S1F))""",
    """'="Optional. A grouping inside the team, such as Training Wing, to keep the File Plan tidy. Does not change the web address."', IX, 504, 328, 56, size=10, visible=S1F))""")
rep("""'="The rest of the file plan code after the team number. Under Team 04, typing 04_03 makes the name start 04_04_03. Leave blank if unsure."', IX + 344, 504, 328, 56, visible=S1F + ' && ' + NEWMODE))""",
    """'="Optional. The file plan code after the team number. Under Team 04, typing 04_03 starts the name 04_04_03."', IX + 344, 504, 328, 56, size=10, visible=S1F + ' && ' + NEWMODE))""")

# step 2
rep("IX, 324, IW, 36, visible=S2N))", "IX, 324, IW, 38, visible=S2N))")
rep("""'="The last part of the library\\'s web address, for example 14_Information_Testing. It is filled in for you from the library name. Change it if you want something shorter, such as 14_InfoTest. Letters, numbers, hyphens and underscores only, no spaces."', IX, 440, IW, 54, visible=S2N))""",
    """'="The last part of the web address, for example 14_Information_Testing. It is filled in from the library name. Edit it if you want something shorter, such as 14_InfoTest. Letters, numbers, hyphens and underscores only."', IX, 440, IW, 56, visible=S2N))""")
rep("IX, 652, IW, 32, size=12, color='=If(%s, RGBA(150, 90, 0, 1), RGBA(176, 40, 30, 1))' % WEB_OK, visible=S2N))",
    "IX, 652, IW, 36, size=11, color='=If(%s, RGBA(150, 90, 0, 1), RGBA(176, 40, 30, 1))' % WEB_OK, visible=S2N))")
rep("IX, 324, IW, 36, visible=S2E))", "IX, 324, IW, 38, visible=S2E))")
rep("IX, 452, IW, 36, visible=S2E))", "IX, 452, IW, 38, visible=S2E))")

# step 3
rep('Switch on for a library that only a small group should see. Permissions are locked down so only SG_Cadets-Admin-Ltd_MEM and SG_IHUB get access. Switching it on also adds (LTD) to the end of the library name and _LTD to the end of its web address for you. Leave off for a normal library.")',
    'Switch on for a library only a small group should see. Permissions are locked down so only SG_Cadets-Admin-Ltd_MEM and SG_IHUB get access, and (LTD) and _LTD are added to the name and web address for you. Leave off for a normal library.")')
rep("IX, 336, IW, 52, visible=S3))", "IX, 336, IW, 58, visible=S3))")
rep("IX, 418, IW, 36, visible=S3N))", "IX, 418, IW, 38, visible=S3N))")
rep('"With _LTD added, the web address name would be longer than 100 characters. Go back and shorten the library name or the web address name."',
    '"With _LTD added, the web address name would be over 100 characters. Go back and shorten the name."')
rep("IX, 656, IW, 32, size=12, color='RGBA(176, 40, 30, 1)', visible=S3N))", "IX, 656, IW, 34, size=11, color='RGBA(176, 40, 30, 1)', visible=S3N))")

# right-hand panel
rep("QX + 24, 202, QW - 48, 36, color=MUTED))", "QX + 24, 202, QW - 48, 40, color=MUTED))")
rep('"Group Search reads a saved list of who can access each Limited library. This button rebuilds that list from SharePoint. It takes about two minutes, runs in the background, and you can keep working. Press it after creating a Limited library, or after changing who has access to a library, so Group Search shows the latest."',
    '"Group Search reads a saved list of who can access each Limited library. This button rebuilds that list from SharePoint (about 2 minutes, in the background, so keep working). Press it after creating a Limited library or changing who has access to one."')
rep("QX + 24, 612, QW - 48, 74, size=12, color=GREY))", "QX + 24, 612, QW - 48, 74, size=10, color=GREY))")
rep("patch(get_block('lblIndexStatus'), Size='=12'", "patch(get_block('lblIndexStatus'), Size='=11'")
rep("patch(get_block('lblIndexStaleness'), X=", "patch(get_block('lblIndexStaleness'), Size='=11', X=")

io.open(p, 'w', encoding='utf-8', newline='').write(s)
print('builder patched')
