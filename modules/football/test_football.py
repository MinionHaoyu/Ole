import unittest

import pandas as pd

from .analysis import AXES, rank
from .pitch import surfaces
from .shots import parse


class FootballTests(unittest.TestCase):
    def test_minutes_and_ties(self):
        sample = pd.DataFrame({k: [1, 1, 2] for k in AXES['ST'].split()})
        sample['minutes'] = [90, 180, 180]
        sample['role'] = 'ST'
        ranked, rates, pct = rank(sample, 'ST', 90, [1]*6)
        self.assertEqual(rates.goals_scored.tolist(), [1, .5, 1])
        self.assertEqual(ranked.rating.tolist(), [75, 0, 75])
        self.assertEqual(ranked.place.tolist(), [1, 3, 1])
        self.assertTrue(rank(sample, 'ST', 450, [1]*6)[0].empty)
        with self.assertRaises(ValueError):
            rank(sample, 'ST', 90, [0]*6)

    def test_conceded_and_weight_change(self):
        data = pd.DataFrame({k: [1, 2] for k in AXES['GK'].split()})
        data['minutes'], data['role'] = 90, 'GK'
        a = rank(data, 'GK', 90, [1,0,0,0,0,0])[0]
        b = rank(data, 'GK', 90, [0,0,1,0,0,0])[0]
        self.assertEqual(a.place.tolist(), [2, 1])
        self.assertEqual(b.place.tolist(), [1, 2])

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
