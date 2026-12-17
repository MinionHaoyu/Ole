"""Refresh the local football snapshot separately from the Dash process."""
from datetime import date, datetime, timezone
import json
from pathlib import Path
import sqlite3
import tempfile

import pandas as pd
import requests

ROOT = Path(__file__).parent
DB = ROOT / 'football.db'
SOURCE = 'https://fantasy.premierleague.com/api/'
FIELDS = ['minutes', 'starts', 'goals_scored', 'assists', 'expected_goals',
          'expected_assists', 'clean_sheets', 'goals_conceded', 'saves',
          'creativity', 'threat', 'recoveries', 'clearances_blocks_interceptions',
          'tackles', 'total_points', 'bps']


def fetch(endpoint):
    response = requests.get(SOURCE + endpoint + '/', timeout=30)
    response.raise_for_status()
    return response.json()


def build(data, fixtures, regions, target=DB):
    stamp = datetime.now(timezone.utc)
    year = int(data['events'][0]['deadline_time'][:4])
    teams = {t['id']: t for t in data['teams']}
    matches = {i: [] for i in teams}
    logs = {}
    seen = set()
    for game in sorted(fixtures, key=lambda g: g['kickoff_time'] or ''):
        if not game['finished']:
            continue
        if game['id'] in seen:
            raise ValueError('Duplicate fixture')
        seen.add(game['id'])
        stats = {s['identifier']: s for s in game['stats']}
        for side, other in [('h', 'a'), ('a', 'h')]:
            team, opponent = game['team_'+side], game['team_'+other]
            a, b = game['team_'+side+'_score'], game['team_'+other+'_score']
            result = 'W' if a > b else 'L' if a < b else 'D'
            label = f"{game['kickoff_time'][:10]} · {teams[team]['short_name']} {a}–{b} {teams[opponent]['short_name']}"
            matches[team].append((result, label))
            for item in stats.get('bps', {}).get(side, []):
                logs.setdefault(item['element'], []).append((label, item['value']))
    players = pd.DataFrame(data['elements']).set_index('id', verify_integrity=True)
    roles = pd.read_csv(ROOT / 'roles.csv').set_index('code', verify_integrity=True).role
    frame = players[FIELDS].apply(pd.to_numeric, errors='coerce')
    frame['role'] = players.element_type.map({1: 'GK', 4: 'ST'}).fillna(players.code.map(roles))
    frame['name'] = [p['known_name'] or f"{p['first_name']} {p['second_name']}" for p in data['elements']]
    frame['club'] = players.team.map(lambda t: teams[t]['name'])
    frame['abbr'] = players.team.map(lambda t: teams[t]['short_name'])
    frame['form'] = players.team.map(lambda t: json.dumps(matches[t][-5:]))
    frame['log'] = [json.dumps(logs.get(i, [])) for i in frame.index]
    frame["region"] = players.region.map({r["id"]: r["name"] for r in regions})
    frame['age'] = players.birth_date.map(lambda b: age(b, stamp.date()) if b else None)
    keep = (~players.removed & frame.minutes.ge(90) & frame.role.notna())
    frame = frame[keep]
    if frame.empty or not seen or frame.role.nunique() != 9:
        raise ValueError('Incomplete snapshot')
    completed = [e['id'] for e in data['events'] if e['finished']]
    week = max(completed, default=None)
    dates = [g['kickoff_time'][:10] for g in fixtures if g['event'] == week and g['finished']]
    metadata = dict(week=week, week_start=min(dates, default=None), week_end=max(dates, default=None),
                    season=f'{year}/{str(year+1)[-2:]}', updated=stamp.isoformat(),
                    fixtures=len(seen), received=len(players), included=len(frame))
    with tempfile.TemporaryDirectory(dir=target.parent) as folder:
        tmp = Path(folder) / 'snapshot'
        db = sqlite3.connect(tmp)
        try:
            frame.to_sql('football_players', db)
            pd.DataFrame([metadata]).to_sql('football_meta', db, index=False)
        finally:
            db.close()
        tmp.replace(target)
    print(metadata)


def age(birth, today):
    born = date.fromisoformat(birth)
    return today.year - born.year - ((today.month, today.day) < (born.month, born.day))


if __name__ == '__main__':
    build(fetch('bootstrap-static'), fetch('fixtures'), fetch('regions'))
