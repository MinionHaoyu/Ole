"""Aggregate completed Premier League matches into a replaceable SQLite snapshot."""
import argparse
from contextlib import closing
import json
import sqlite3
import tempfile
from pathlib import Path

import pandas as pd

from .soccer_data import Client, DB, ROOT, LEAGUE, SEASON

CLUBS = dict(zip(['Arsenal','Aston Villa','Bournemouth','Brentford','Brighton & Hove Albion',
                  'Chelsea','Coventry City','Crystal Palace','Everton','Fulham','Hull City',
                  'Ipswich Town','Leeds United','Liverpool','Manchester City','Manchester United',
                  'Newcastle United','Nottingham Forest','Tottenham Hotspur','Sunderland'],
                 'ARS AVL BOU BRE BHA CHE COV CRY EVE FUL HUL IPS LEE LIV MCI MUN NEW NFO TOT SUN'.split()))
FIELDS = {
    'minutes_played':'minutes', 'started':'starts', 'passing.total_passes':'passes',
    'passing.accurate_passes':'completed', 'passing.key_passes':'key_passes',
    'passing.assists':'assists', 'passing.total_crosses':'crosses',
    'passing.accurate_crosses':'accurate_crosses', 'passing.total_long_balls':'long_balls',
    'passing.accurate_long_balls':'long_completed', 'shooting.goals':'goals_scored',
    'shooting.total_shots':'shots', 'shooting.shots_on_target':'on_target',
    'shooting.expected_goals':'expected_goals', 'shooting.expected_assists':'expected_assists',
    'duels.duel_won':'won', 'duels.duel_lost':'lost', 'duels.aerial_won':'aerials',
    'duels.won_contest':'dribbles', 'defending.tackles':'tackles',
    'defending.interceptions':'interceptions', 'defending.clearances':'clearances',
    'defending.ball_recoveries':'recoveries', 'goalkeeping.saves':'saves',
}


def clean(games, records):
    matches, sides = [], []
    for g in games:
        h, a = g['home_team'], g['away_team']
        x, y = g['score']['home'], g['score']['away']
        matches.append((g['id'], g['utc_date'], h['name'], a['name'], x, y, g['xg_quality']))
        for team, scored, conceded in ((h,x,y), (a,y,x)):
            result = 'W' if scored > conceded else 'L' if scored < conceded else 'D'
            label = f"{g['utc_date'][:10]} · {h['name']} {x}–{y} {a['name']}"
            sides.append((g['id'], team['id'], team['name'], conceded, result, label))
    fixtures = pd.DataFrame(matches, columns='match_id date home away home_goals away_goals quality'.split())
    fixtures['date'] = pd.to_datetime(fixtures.date, utc=True)
    teams = pd.DataFrame(sides, columns='match_id team_id club against result label'.split())
    teams = teams.merge(fixtures, validate='many_to_one').sort_values('date')
    if not records:
        raise ValueError('No appearance data')
    data = pd.json_normalize(records).rename(columns=FIELDS)
    count = len(data)
    keys = ['match_id','player_id']
    data = data[keys + ['player_name','team_id','position','played'] + list(FIELDS.values())].drop_duplicates()
    if data.duplicated(keys).any() or data[keys].isna().any().any():
        raise ValueError('Conflicting or missing appearance identifiers')
    data = data.loc[data.played.eq(True)].copy()
    for col in FIELDS.values():
        data[col] = pd.to_numeric(data[col], errors='raise').astype(
            'float64' if col.startswith('expected_') else 'Int64')
    if data.minutes.isna().any() or (data.minutes < 0).any():
        raise ValueError('Unknown playing time')
    for made, attempts in [('completed','passes'), ('accurate_crosses','crosses'),
                           ('long_completed','long_balls'), ('on_target','shots'),
                           ('goals_scored','shots')]:
        if (data[made] > data[attempts]).any():
            raise ValueError(f'{made} exceeds {attempts}')
    data['name'] = data.player_name.str.split().str.join(' ')
    data = data.merge(teams, how='left', on=['match_id','team_id'], validate='many_to_one')
    if data.club.isna().any() or data.groupby(['match_id','team_id']).ngroups != len(teams):
        raise ValueError('Missing player statistics or unknown team')
    if not data.groupby(['match_id','team_id']).starts.sum().eq(11).all():
        raise ValueError('Incomplete starting XI')
    # No attempts imply zero xG. A missing xA remains unknown, even with zero assists.
    data.loc[data.shots.eq(0) & data.expected_goals.isna(), 'expected_goals'] = 0.
    data.loc[~data.quality.eq('full'), ['expected_goals','expected_assists']] = float('nan')
    data['xa_minutes'] = data.minutes.where(data.expected_assists.notna(), 0)
    data['xg_minutes'] = data.minutes.where(data.expected_goals.notna(), 0)
    keeper = data.position.eq('G')
    single = keeper.groupby([data.match_id, data.team_id]).transform('sum').eq(1)
    full = keeper & single & data.minutes.ge(90)
    data['goals_conceded'] = data.against.where(full)
    data['clean_sheets'] = data.against.eq(0).astype(int).where(full)
    data['keeper_minutes'] = data.minutes.where(full, 0)
    data['keeper_saves'] = data.saves.where(full)
    return fixtures, teams, data.sort_values('date'), count


def ratio(wins, total):
    return wins.mul(100).div(total.where(total.gt(0))).astype(float)


def aggregate(data, teams, roles):
    by = data.groupby('player_id')
    columns = list(FIELDS.values()) + ['xg_minutes','xa_minutes','keeper_minutes',
                                      'goals_conceded','clean_sheets','keeper_saves']
    frame = by[columns].sum(min_count=1)
    for col in set(FIELDS.values()) - {'expected_assists','expected_goals'}:
        frame[col] = frame[col].where(by[col].count().eq(by.size()))
    frame['appearances'] = by.size()
    frame[['name','club','team_id']] = by[['name','club','team_id']].last()
    frame['abbr'] = frame.club.map(CLUBS)
    form = {i: json.dumps(list(zip(g.result, g.label))[-5:]) for i,g in teams.groupby('team_id')}
    frame['form'] = frame.team_id.map(form)
    frame['role'] = frame.index.map(roles).astype(object)
    frame.loc[by.position.first().eq('G'),'role'] = 'GK'
    frame['shot_pct'] = ratio(frame.on_target, frame.shots)
    frame['conversion'] = ratio(frame.goals_scored, frame.shots)
    frame['pass_pct'] = ratio(frame.completed, frame.passes)
    frame['cross_pct'] = ratio(frame.accurate_crosses, frame.crosses)
    frame['duel_pct'] = ratio(frame.won, frame.won + frame.lost)
    frame['long_pct'] = ratio(frame.long_completed, frame.long_balls)
    frame['save_pct'] = ratio(frame.keeper_saves, frame.keeper_saves + frame.goals_conceded)
    return frame.rename_axis('id')


def build(client, target=DB):
    from .analysis import AXES, rank
    games = client.fixtures()
    records = [dict(p, match_id=g['id']) for g in games for p in client.players(g['id'])]
    fixtures, teams, apps, count = clean(games, records)
    roles = pd.read_csv(ROOT / 'soccer_roles.csv').set_index('id', verify_integrity=True).role
    players = aggregate(apps, teams, roles)
    eligible = players.loc[players.minutes.ge(90) & players.role.isin(AXES)].copy()
    sizes = {r: len(rank(eligible, r, 450, [1]*6)[0]) for r in AXES}
    if not min(sizes.values()) or eligible.abbr.isna().any():
        raise ValueError(f'Incomplete snapshot {sizes}')
    stamp = json.loads((client.cache / (SEASON+'.json')).read_text())['retrieved']
    metadata = dict(season='2026/27', season_id=SEASON, competition_id=LEAGUE, updated=stamp,
                    fixtures=len(games), received=count, appearances=len(apps),
                    players=len(players), included=len(eligible), eligible450=sum(sizes.values()))
    with tempfile.TemporaryDirectory(dir=target.parent) as folder:
        tmp = Path(folder) / 'soccer.db'
        with closing(sqlite3.connect(tmp)) as db:
            fixtures.to_sql('football_matches', db, index=False)
            apps[['match_id','player_id','team_id','name','position', *FIELDS.values(),
                  'xa_minutes','xg_minutes','keeper_minutes','goals_conceded','clean_sheets']].to_sql(
                      'football_appearances', db, index=False)
            eligible.to_sql('football_players', db)
            pd.DataFrame([metadata]).to_sql('football_meta', db, index=False)
            db.executescript("""
                CREATE UNIQUE INDEX match_key ON football_matches(match_id);
                CREATE UNIQUE INDEX appearance_key ON football_appearances(match_id, player_id);
                CREATE UNIQUE INDEX player_key ON football_players(id);
            """)
            if db.execute('PRAGMA integrity_check').fetchone()[0] != 'ok':
                raise ValueError('SQLite integrity check failed')
        tmp.replace(target)
    print(metadata, sizes)
    return metadata


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--offline', action='store_true')
    build(Client(offline=parser.parse_args().offline))
