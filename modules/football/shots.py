"""Optional last completed gameweek shot sample. No provider IDs are shared."""
import sqlite3
import tempfile
from pathlib import Path
import time

import pandas as pd
import requests

from .data_pipeline import DB

URL = 'https://site.api.espn.com/apis/site/v2/sports/soccer/eng.1/'
SHOT_DB = DB.with_name('shots.db')


def get(resource, **params):
    response = requests.get(URL + resource, params=params, timeout=20)
    response.raise_for_status()
    return response.json()


def parse(summary, event):
    rows = {}
    for item in summary['commentary']:
        play = item.get('play') or {}
        kind = play.get('type', {}).get('type', '')
        if not (kind.startswith(('shot-', 'goal---')) or kind in ('goal', 'penalty---scored')):
            continue
        x, y = play.get('fieldPositionX'), play.get('fieldPositionY')
        if x is None or y is None or not (0 <= x <= 100 and 0 <= y <= 100):
            continue
        if play.get('fieldPosition2X') == 0:
            x, y = 100-x, 100-y
        rows[play['id']] = dict(event=event['id'], match=event['name'], date=event['date'][:10],
                                player=play['participants'][0]['athlete']['displayName'],
                                club=play['team']['displayName'], minute=play['clock']['displayValue'],
                                outcome=play['type']['text'], x=x, y=y)
    return list(rows.values())


def refresh():
    with sqlite3.connect(DB.as_uri()+'?mode=ro', uri=True) as db:
        start, end, week = db.execute('SELECT week_start, week_end, week FROM football_meta').fetchone()
    if not start or not end:
        raise ValueError("No completed gameweek")
    events = [event for day in pd.date_range(start, end)
              for event in get("scoreboard", dates=day.strftime("%Y%m%d"))["events"]]
    rows = []
    for event in events:
        if not event['status']['type']['completed']:
            continue
        time.sleep(.5)
        summary = get('summary', event=event['id'])
        sample = parse(summary, event)
        expected = sum(stat['value'] for t in summary['rosters'] for p in t['roster']
                       for stat in p.get('stats', []) if stat['name'] == 'totalShots')
        if len(sample) != expected:
            raise ValueError(f"Shot count mismatch for {event['id']}")
        print(event['name'], len(sample), expected, flush=True)
        rows.extend(sample)
    if not rows:
        raise ValueError('No geolocated shots')
    with tempfile.TemporaryDirectory(dir=DB.parent) as folder:
        tmp = Path(folder) / 'shots.db'
        conn = sqlite3.connect(tmp)
        try:
            pd.DataFrame(rows).assign(week=week, start=start, end=end).to_sql('football_shots', conn, index=False)
        finally:
            conn.close()
        tmp.replace(SHOT_DB)


if __name__ == '__main__':
    refresh()
