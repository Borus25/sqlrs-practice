from difflib import SequenceMatcher
from pathlib import Path


def read_inserts(side):
    path = Path('testdata/diff-db') / side / 'data.sql'
    lines = path.read_text(encoding='utf-8').splitlines()
    if lines and lines[0].lstrip().startswith('--'):
        lines = lines[1:]
    commands = [s.strip() for s in lines if s.strip()]
    if not commands or any(not s.startswith('INSERT INTO ') or not s.endswith(';') for s in commands):
        raise SystemExit(f'{path}: expected one INSERT per line')
    return commands


def prefix(a, b):
    n = 0
    for x, y in zip(a, b):
        if x != y:
            break
        n += 1
    return n


def lcs(a, b):
    n, m = len(a), len(b)
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    for i in reversed(range(n)):
        for j in reversed(range(m)):
            dp[i][j] = 1 + dp[i+1][j+1] if a[i] == b[j] else max(dp[i+1][j], dp[i][j+1])
    i = j = 0
    pairs = []
    while i < n and j < m:
        if a[i] == b[j]:
            pairs.append((i, j))
            i, j = i + 1, j + 1
        elif dp[i+1][j] >= dp[i][j+1]:
            i += 1
        else:
            j += 1
    return pairs


if __name__ == '__main__':
    a, b = read_inserts('left'), read_inserts('right')
    p, s = prefix(a, b), prefix(reversed(a), reversed(b))
    i, j, k = SequenceMatcher(None, a, b, autojunk=False).find_longest_match(0, len(a), 0, len(b))
    methods = {
        'prefix': [(x, x) for x in range(p)],
        'suffix': [(len(a)-s+x, len(b)-s+x) for x in range(s)],
        'contiguous': [(i+x, j+x) for x in range(k)],
        'LCS': lcs(a, b),
    }
    for name, pairs in methods.items():
        print(f'{name}: {len(pairs)}')
        for x, y in pairs:
            print(f'  left #{x+1} ↔ right #{y+1}: {a[x]}')
