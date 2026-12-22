"""Вклад axagent на GitHub с открытой страницы, ключей не нужно. Пишет count.json."""
import json, re, urllib.request
h = urllib.request.urlopen('https://github.com/users/axagent/contributions', timeout=30).read().decode()
total = int(re.search(r'([\d,]+)\s+contributions?\s+in the last year', h)[1].replace(',', ''))
date = dict(re.findall(r'data-date="([\d-]+)"[^>]*?id="([^"]+)"', h))
n = {i: 0 if v == 'No' else int(v.replace(',', '')) for i, v in re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>\s*(No|[\d,]+) contribution', h)}
days = [(d, n[i]) for d, i in sorted(date.items())]
assert sum(c for _, c in days) == total, (sum(c for _, c in days), total)
first = next(k for k, (_, c) in enumerate(days) if c)
json.dump({'total': total, 'days': days[max(first, len(days) - 13):]}, open('count.json', 'w'))
print(total, days[-7:])
