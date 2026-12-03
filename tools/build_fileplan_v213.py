import io, sys

SRC, OUT = sys.argv[1], sys.argv[2]
text = io.open(SRC, encoding='utf-8', newline='').read()
nl = '\r\n' if '\r\n' in text else '\n'
text = text.replace('\r\n', '\n')

OLD = 'SubSortKey, If(IsBlank(SubTeamName) || SubTeamName = "", "", SubTeamName), RankInGroup, If(IsBlank(SubTeamName) || SubTeamName = "", 1, 2)'
NEW = 'SubSortKey, If(IsBlank(SubTeamName) || SubTeamName = "", "zzz_none", SubTeamName), RankInGroup, If(IsBlank(SubTeamName) || SubTeamName = "", 1, 2)'
n = text.count(OLD)
assert n == 3, n
text = text.replace(OLD, NEW)
assert 'SubSortKey, If(IsBlank(SubTeamName) || SubTeamName = "", "",' not in text

io.open(OUT, 'w', encoding='utf-8', newline='').write(text.replace('\n', nl))
print('wrote', OUT, 'replaced', n, 'sort keys')
