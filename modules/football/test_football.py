import unittest

import pandas as pd

from .analysis import AXES, RATIOS, EXPOSURE, rank
from .pitch import surfaces
from .shots import parse


class FootballTests(unittest.TestCase):
    def test_transient_soccer_errors(self):
        from unittest.mock import Mock, patch
        from .soccer_data import Client
        import requests

        with patch('modules.football.soccer_data.key', return_value='test'), patch('time.sleep'):
            client = Client()
            ok = Mock(status_code=200)
            ok.json.return_value = {'data': [1]}
            client.http.get = Mock(side_effect=[Mock(status_code=502), requests.Timeout(), ok])
            self.assertEqual(client.get('matches'), {'data': [1]})
            self.assertEqual(client.calls, 3)
            for status, attempts in [(503, 4), (401, 1), (429, 1)]:
                client.http.get = Mock(return_value=Mock(status_code=status))
                with self.assertRaisesRegex(RuntimeError, f'HTTP {status}'):
                    client.get('matches')
                self.assertEqual(client.http.get.call_count, attempts)

    def test_report_theme_preserves_comparison_data(self):
        from .profile_charts import RED, GREEN, comparisons

        players = pd.DataFrame({'name': ['A', 'B']})
        rates = pd.DataFrame({key: [1., 2.] for key in AXES['GK'].split()})
        pct = pd.DataFrame({key: [0., 100.] for key in rates})
        args = (players, rates, pct, 0, 1, 'saves')
        plain = comparisons(*args)
        report = comparisons(*args, report=True)
        for base, styled in zip(plain, report):
            self.assertEqual(len(base.data), len(styled.data))
            for a, b in zip(base.data, styled.data):
                for axis in ('r', 'theta', 'x', 'y'):
                    if axis in a and a[axis] is not None:
                        self.assertEqual(list(a[axis]), list(b[axis]))
        self.assertEqual(tuple(t.marker.color for t in report[1].data), (RED, GREEN))
        self.assertEqual(report[1].layout.xaxis.range, (0,100))
        self.assertEqual(report[1].layout.barmode, 'group')
        self.assertEqual([s.x0 for s in report[2].layout.shapes], [1., 2.])
        self.assertTrue(all(t.textposition == 'outside' for t in report[1].data))

    def test_head_to_head_labels_use_rates_but_lengths_use_percentiles(self):
        from .profile_charts import comparisons

        players = pd.DataFrame({'name': ['A', 'B']})
        rates = pd.DataFrame({'saves': [2.5333, 3.6667], 'save_pct': [77.551, 100.],
                              'goals_conceded': [.7333, 1.]})
        pct = pd.DataFrame({'saves': [25, 85], 'save_pct': [85, 100], 'goals_conceded': [95, 0]})
        for report in (True, False):
            bars = comparisons(players, rates, pct, 0, 1, 'saves', report=report)[1]
            self.assertFalse(bars.layout.xaxis.showticklabels)
            self.assertEqual(list(bars.data[0].x), [25, 85, 95])
            self.assertEqual(list(bars.data[1].x), [85, 100, 0])
            self.assertEqual(list(bars.data[0].text), ['2.53', '77.6%', '0.73'])
            self.assertEqual(list(bars.data[1].text), ['3.67', '100.0%', '1.00'])

    def test_rose_area_encodes_position_percentile(self):
        from .profile_charts import sector_radius

        for percentile in (0, 25, 50, 85, 100):
            radius = sector_radius(percentile)
            self.assertAlmostEqual((radius**2 - 10**2) / (99**2 - 10**2), percentile / 100)

    def test_roster_sorting_preserves_position_rank(self):
        import json
        from .app import order_roster, sort_options

        players = pd.DataFrame(dict(
            name=['Zoë', 'Álex', 'Matt'], club=['Arsenal', 'Everton', 'Chelsea'],
            rating=[90, 50, 60], place=[1, 3, 2], starts=[4, 7, 2],
            minutes=[380, 740, 210], first=[1, 3, 2],
            form=[json.dumps([[r, 'fixture'] for r in form])
                  for form in ['DLLLL', 'WWDDL', 'WWDDL']]))
        expected = dict(place=[0,2,1], name=[1,2,0], starts=[1,0,2], club=[0,2,1],
                        rating=[0,2,1], minutes=[1,0,2], first=[1,2,0], form_points=[2,1,0])
        for key, order in expected.items():
            for suffix, indices in [('', order), ('-reverse', [0,2,1] if key == 'form_points'
                                                 else order[::-1])]:
                self.assertIn(key+suffix, sort_options())
                rows = order_roster(players, key+suffix)
                self.assertEqual(rows.index.tolist(), indices)
                pd.testing.assert_series_equal(rows.place.sort_index(), players.place)
        self.assertEqual(order_roster(players, 'form_points').form_points.tolist(), [8,8,1])

    def test_badges_cover_season_clubs(self):
        from .badges import CLUB_IDS, source
        from .data_pipeline import CLUBS

        self.assertEqual(set(CLUB_IDS), set(CLUBS.values()))
        self.assertEqual(len(set(CLUB_IDS.values())), 20)
        self.assertTrue(source('PL'))
        self.assertIsNone(source('UNKNOWN'))

    def test_radar_cards_follow_axis_order(self):
        import json
        from .app import radar

        for role, fields in AXES.items():
            values = pd.Series(1.0, index=fields.split())
            chart = radar(values * 80, values, values / 2, role, 12)
            cards = json.loads(getattr(chart, 'data-cards'))
            self.assertEqual(len(cards), 6)
            self.assertEqual(len(chart.children.figure.data), 1)
            self.assertEqual(list(chart.children.figure.data[0].r), [80] * 7)
            for key, card in zip(values.index, cards):
                suffix = '× 100' if key in RATIOS else (
                    '÷ covered minutes × 90' if key in EXPOSURE else '÷ minutes × 90')
                self.assertTrue(card['formula'].endswith(suffix))
                self.assertEqual(card['median'], '0.50')
                self.assertIn('12 eligible', card['cohort'])
                if key == 'expected_assists':
                    self.assertEqual(card['title'], 'Chance Creation')
                if key == 'goals_conceded':
                    self.assertIn('Lower is better', card['description'])

    def test_personal_report(self):
        from .profile_charts import rose, match_form, appearance_series
        rates = pd.Series([.87, .74, 48.1, 0, 2.22, 24.1], index=AXES['ST'].split())
        wheel = rose(rates, rates*0 + 50, 'shot_pct')
        buttons = wheel.children[1:]
        self.assertEqual([getattr(b,'data-metric') for b in buttons], list(rates.index))
        self.assertEqual([getattr(b,'aria-pressed') for b in buttons].count('true'), 1)
        self.assertEqual(buttons[2].children[0].children, '48.1%')
        rows = pd.DataFrame(dict(shots=[0,2,4], on_target=[0,0,3], minutes=[10,30,90],
                                 date=['2026-08-15','2026-08-22','2026-08-29'], home='A', away='B'))
        values = appearance_series(rows, 'shot_pct')
        self.assertTrue(pd.isna(values[0]))
        self.assertEqual(values[1:].tolist(), [0,75])
        form = match_form(rows, 'shot_pct')
        for axis in (form.layout.xaxis, form.layout.yaxis):
            self.assertGreaterEqual(axis.tickfont.size, 15)
            self.assertGreaterEqual(axis.tickfont.weight, 600)
        self.assertEqual(form.data[0].textposition, 'none')
        self.assertEqual(list(form.data[1].x), ['2026-08-22'])
        self.assertEqual(list(form.data[2].x), ['2026-08-15'])

    def test_minutes_and_ties(self):
        sample = pd.DataFrame({k: [1, 1, 2] for k in AXES['ST'].split()})
        sample['minutes'] = [90, 180, 180]
        sample['xg_minutes'] = sample.minutes
        sample['role'] = 'ST'
        sample['shot_pct'] = sample['conversion'] = [50, 25, 50]
        ranked, rates, pct = rank(sample, 'ST', 90, [1]*6)
        self.assertEqual(rates.goals_scored.tolist(), [1, .5, 1])
        self.assertEqual(rates.shot_pct.tolist(), [50, 25, 50])
        self.assertEqual(ranked.rating.tolist(), [75, 0, 75])
        self.assertEqual(ranked.place.tolist(), [1, 3, 1])
        self.assertTrue(rank(sample, 'ST', 450, [1]*6)[0].empty)
        with self.assertRaises(ValueError):
            rank(sample, 'ST', 90, [0]*6)

    def test_conceded_and_weight_change(self):
        data = pd.DataFrame({k: [1, 2] for k in AXES['GK'].split()})
        data['minutes'], data['role'] = 90, 'GK'
        data['keeper_minutes'] = 90
        a = rank(data, 'GK', 90, [1,0,0,0,0,0])[0]
        b = rank(data, 'GK', 90, [0,0,0,1,0,0])[0]
        self.assertEqual(a.place.tolist(), [2, 1])
        self.assertEqual(b.place.tolist(), [1, 2])

    def test_undefined_percentage_and_covered_minutes(self):
        from .data_pipeline import ratio
        pct = ratio(pd.Series([0, 2]), pd.Series([0, 4]))
        self.assertTrue(pd.isna(pct[0]))
        self.assertEqual(pct[1], 50)
        data = pd.DataFrame({k:[1,1] for k in AXES['CM'].split()})
        data['minutes'], data['role'], data['xa_minutes'] = 180, 'CM', [90,0]
        group, rates, scores = rank(data, 'CM', 90, [1]*6)
        self.assertEqual(rates.expected_assists.tolist(), [1.0])
        self.assertEqual(group.rating.tolist(), [50])

    def test_client_pagination_and_conflicts(self):
        from tempfile import TemporaryDirectory
        from pathlib import Path
        from unittest.mock import Mock
        from .soccer_data import Client, LEAGUE, SEASON
        with TemporaryDirectory() as folder:
            c = Client(Path(folder))
            pages = [dict(data=[dict(id=i, season_id=SEASON, competition_id=LEAGUE,
                                     status='finished')], meta=dict(total=2,total_pages=2)) for i in (1,2)]
            c.get = Mock(side_effect=pages)
            self.assertEqual(len(c.fixtures()), 2)
            self.assertEqual(c.get.call_args.kwargs['page'], 2)
            c.get = Mock(side_effect=[pages[0],pages[0]])
            with self.assertRaises(ValueError):
                c.fixtures()
            self.assertEqual(len(Client(Path(folder), offline=True).fixtures()), 2)

    def test_shot_conservation(self):
        shot = dict(id='abc', type=dict(type='goal', text='Goal'),
                    fieldPositionX=7, fieldPositionY=61, fieldPosition2X=0,
                    participants=[dict(athlete=dict(displayName='Example'))],
                    team=dict(displayName='Club'), clock=dict(displayValue="5'"))
        summary = dict(commentary=[{}, dict(play=shot), dict(play=shot)])
        rows = parse(summary, dict(name='Match', id='1', date='2026-01-01'))
        self.assertEqual(len(rows), 1)
        self.assertEqual((rows[0]['x'], rows[0]['y']), (93, 39))
        _, grid, _, _, density = surfaces(pd.DataFrame(rows))
        self.assertEqual(grid.sum(), 1)
        self.assertAlmostEqual(density.sum(), 1)


class SnapshotTests(unittest.TestCase):
    def test_offline_replay_and_trace(self):
        import sqlite3
        from contextlib import closing
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from .data_pipeline import build
        from .soccer_data import CACHE, SEASON, Client

        if not (CACHE / (SEASON + '.json')).exists():
            self.skipTest('No private match cache')
        with TemporaryDirectory() as folder:
            file = Path(folder) / 'test.db'
            client = Client(offline=True)
            meta = build(client, file)
            self.assertEqual(meta, build(client, file))
            self.assertEqual(client.calls, 0)
            with closing(sqlite3.connect(file)) as db:
                d = pd.read_sql('SELECT * FROM football_players', db, index_col='id')
                totals = pd.read_sql('''SELECT player_id, SUM(minutes) minutes,
                    SUM(goals_scored) goals FROM football_appearances
                    GROUP BY player_id''', db, index_col='player_id')
                self.assertTrue(totals.loc[d.index,'minutes'].eq(d.minutes).all())
                self.assertTrue(totals.loc[d.index,'goals'].eq(d.goals_scored).all())
                self.assertEqual(len(d), meta['included'])
                self.assertTrue(d.index.is_unique)
            for role in AXES:
                group, rates, pct = rank(d, role, 450, [1]*6)
                self.assertGreater(len(group), 0)
                self.assertEqual(rates.shape[1], 6)
                self.assertTrue(((pct >= 0) & (pct <= 100)).all().all())
            original = file.read_bytes()
            from unittest.mock import patch
            with patch.object(client, 'players', return_value=[]):
                with self.assertRaises(ValueError):
                    build(client, file)
            self.assertEqual(file.read_bytes(), original)
