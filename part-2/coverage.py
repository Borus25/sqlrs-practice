from compare import lcs, read_inserts

left, right = read_inserts('left'), read_inserts('right')
if len(left) != 3 or "'bob'" not in left[1]:
    raise SystemExit('Left recipe changed: review the control fixture')
recipes = {'left': left, 'right': right, 'control': left[:1] + left[2:]}
fragments = {
    'alice → bob': left[:2],
    'alice': left[:1],
    'orders': left[-1:],
    'LCS': [left[i] for i, _ in lcs(left, right)],
}
for title, fragment in fragments.items():
    n = len(fragment)
    hits = {name: [i+1 for i in range(len(seq)-n+1) if seq[i:i+n] == fragment]
            for name, seq in recipes.items()}
    count = sum(bool(positions) for positions in hits.values())
    print(f'{title}: {count}/{len(recipes)}; {hits}')
