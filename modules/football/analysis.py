"""Rank eligible season rows before applying any display sort."""
import pandas as pd

LABELS = dict(goals_scored='Goals', assists='Assists', expected_goals='xG',
              expected_assists='xA', threat='Threat', creativity='Creativity',
              recoveries='Recoveries', tackles='Tackles', clean_sheets='Clean sheets',
              goals_conceded='Conceded', saves='Saves', bps='BPS',
              clearances_blocks_interceptions='CBI', total_points='FPL points')
AXES = {
    'ST': 'goals_scored expected_goals threat assists expected_assists creativity',
    'LW': 'goals_scored assists expected_assists creativity threat recoveries',
    'CM': 'assists expected_assists creativity recoveries tackles threat',
    'DM': 'tackles recoveries clearances_blocks_interceptions creativity expected_assists assists',
    'LB': 'tackles recoveries clearances_blocks_interceptions clean_sheets expected_assists creativity',
    'CB': 'tackles recoveries clearances_blocks_interceptions clean_sheets goals_conceded threat',
    'GK': 'saves clean_sheets goals_conceded recoveries bps total_points'
}
AXES.update(RW=AXES['LW'], RB=AXES['LB'])


def rank(data, role, minimum, weights):
    axes = AXES[role].split()
    group = data[(data.role == role) & (data.minutes >= minimum)].dropna(subset=axes).copy()
    rates = group[axes].div(group.minutes, axis=0) * 90
    oriented = rates.copy()
    if 'goals_conceded' in axes:
        oriented.goals_conceded *= -1
    pct = (oriented.rank(method='average') - 1) * 100 / max(1, len(group)-1)
    if len(group) == 1:
        pct[:] = 50
    weights = pd.Series(weights, index=axes, dtype=float)
    if weights.min() < 0 or weights.sum() <= 0:
        raise ValueError('Choose at least one positive weight')
    group['rating'] = (pct @ weights / weights.sum()).round(1)
    group['place'] = group.rating.rank(method='min', ascending=False).astype(int)
    return group, rates, pct
