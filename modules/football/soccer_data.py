"""Server-side Soccer Data client. Cache only sports records, never headers."""
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import time

import requests

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / '.soccer-data'
DB = ROOT / 'soccer.db'
BASE = 'https://api.soccer-data.co/v1/'
LEAGUE = 'competition_705uv6jm8myn'
SEASON = 'season_hr1ie7yrsdmt'


def key():
    config = ROOT.parents[1] / '.env'
    for name in ('SOCCER_DATA_API_KEY', 'SOCCER_DATA_KEY'):
        if os.getenv(name):
            return os.environ[name].strip()
        if config.is_file():
            for line in config.read_text().splitlines():
                field, _, value = line.partition('=')
                if field.strip() == name and value.strip():
                    return value.strip().strip("'\"")
    raise RuntimeError('Set SOCCER_DATA_API_KEY in your environment or local .env')


class Client:
    def __init__(self, cache=CACHE, offline=False):
        self.cache = cache
        self.offline = offline
        self.http = requests.Session()
        self.calls = 0
        self.next_call = 0

    def get(self, path, **params):
        headers = {'X-Api-Key': key()}
        for attempt in range(4):
            time.sleep(max(0, self.next_call - time.monotonic()))
            self.calls += 1
            try:
                res = self.http.get(BASE + path, params=params, headers=headers,
                                    timeout=(10, 45), allow_redirects=False)
            except (requests.Timeout, requests.ConnectionError):
                if attempt == 3:
                    raise
            else:
                if res.status_code not in (500, 502, 503, 504) or attempt == 3:
                    break
            self.next_call = time.monotonic() + 2 ** (attempt + 1)
        self.next_call = time.monotonic() + 1.05
        if res.status_code != 200:
            raise RuntimeError(f'{path} HTTP {res.status_code}. Check plan, key and quota.')
        payload = res.json()
        if not isinstance(payload, dict) or 'data' not in payload:
            raise ValueError(f'Unexpected response for {path}')
        if self.calls == 1 or self.calls % 25 == 0:
            print(self.calls, 'requests, remaining today:', res.headers.get('X-Daily-Quota-Remaining'), flush=True)
        return payload

    def records(self, name, loader, refresh=False):
        if not re.fullmatch(r'[a-zA-Z0-9_-]+', name):
            raise ValueError('Invalid cache id')
        file = self.cache / (name + '.json')
        if file.exists() and (not refresh or self.offline):
            return json.loads(file.read_text())['data']
        if self.offline:
            raise FileNotFoundError(f'Missing cached response for {name}')
        rows = loader()
        if not rows:
            raise ValueError(f'Empty response for {name}')
        self.cache.mkdir(exist_ok=True, parents=True)
        tmp = file.with_suffix('.tmp')
        tmp.write_text(json.dumps(dict(data=rows, retrieved=datetime.now(timezone.utc).isoformat())))
        tmp.replace(file)
        return rows

    def fixtures(self):
        def pages():
            rows = []
            page = 1
            while True:
                result = self.get('matches', competition_id=LEAGUE, season_id=SEASON,
                                  status='finished', per_page=100, page=page)
                rows.extend(result['data'])
                if page >= result['meta']['total_pages']:
                    break
                page += 1
            if len(rows) != result['meta']['total'] or len({r['id'] for r in rows}) != len(rows):
                raise ValueError('Incomplete or duplicated fixture pages')
            if any(r['status'] != 'finished' or r['competition_id'] != LEAGUE or
                   r['season_id'] != SEASON for r in rows):
                raise ValueError('Unexpected fixture scope')
            return rows
        return self.records(SEASON, pages, refresh=True)

    def players(self, match_id):
        return self.records(match_id, lambda: self.get(f'matches/{match_id}/player-stats')['data'])

    def season_stats(self, player_id):
        return self.records(player_id + '_' + SEASON,
                            lambda: self.get(f'players/{player_id}/stats', season_id=SEASON)['data'],
                            refresh=True)


if __name__ == '__main__':
    client = Client()
    games = client.fixtures()
    print(len(games), 'finished Premier League matches')
    rows = client.players(games[0]['id'])
    print(games[0]['id'], len(rows), 'players')
    for section in ('passing', 'shooting', 'duels', 'defending', 'goalkeeping'):
        print(section, sorted({k for row in rows for k, v in (row.get(section) or {}).items() if v is not None}))
    sample = client.season_stats(next(r['player_id'] for r in rows if r['position'] != 'G' and r['played']))
    print('Season duels:', sorted(sample.get('duels', {})))
