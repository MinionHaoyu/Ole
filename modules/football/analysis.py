"""Rank players by six role-specific measures within a minutes cohort."""
import pandas as pd

LABELS = dict(goals_scored='Goals', assists='Assists', expected_goals='xG', expected_assists='xA',
              shot_pct='On target %', conversion='Goal %', aerials='Aerials won',
              dribbles='Take-ons', key_passes='Key passes', accurate_crosses='Acc. crosses',
              pass_pct='Pass %', completed='Completed', tackles='Tackles',
              interceptions='Interceptions', duel_pct='Duel %', recoveries='Recoveries',
              cross_pct='Cross %', clearances='Clearances', saves='Saves', save_pct='Save %',
              clean_sheets='Clean sheets', goals_conceded='Conceded', long_pct='Long pass %')
AXES = {
    'ST': 'goals_scored expected_goals shot_pct assists aerials conversion',
    'LW': 'goals_scored assists expected_assists dribbles key_passes accurate_crosses',
    'CM': 'pass_pct key_passes expected_assists completed tackles interceptions',
    'DM': 'tackles interceptions duel_pct pass_pct completed recoveries',
    'LB': 'tackles interceptions cross_pct accurate_crosses assists key_passes',
    'CB': 'tackles interceptions clearances recoveries aerials pass_pct',
    'GK': 'saves save_pct clean_sheets goals_conceded long_pct pass_pct'
}
AXES.update(RW=AXES['LW'], RB=AXES['LB'])
RATIOS = dict(shot_pct='On target ÷ shots', conversion='Goals ÷ shots',
              cross_pct='Accurate crosses ÷ crosses', pass_pct='Completed ÷ attempted passes',
              duel_pct='Won ÷ (won + lost)', long_pct='Accurate ÷ attempted long balls',
              save_pct='Saves ÷ (saves + conceded)')
EXPOSURE = {'expected_assists':'xa_minutes', 'expected_goals':'xg_minutes',
            'clean_sheets':'keeper_minutes', 'goals_conceded':'keeper_minutes'}


def rank(data, role, minimum, weights):
    axes = AXES[role].split()
    group = data[(data.role == role) & (data.minutes >= minimum)].dropna(subset=axes).copy()
    rates = group[axes].astype(float)
    for k in axes:
        if k not in RATIOS:
            minutes = group[EXPOSURE.get(k, 'minutes')]
            rates[k] = rates[k].mul(90).div(minutes.where(minutes.gt(0)))
    rates = rates.dropna()
    group = group.loc[rates.index].copy()
    oriented = rates.copy()
    if 'goals_conceded' in axes:
        oriented.goals_conceded *= -1
    pct = (oriented.rank(method='average') - 1) * 100 / max(1, len(group)-1)
    if len(group) == 1:
        pct[:] = 50
    weights = pd.Series(weights, index=axes, dtype=float)
    if weights.isna().any() or weights.min() < 0 or weights.sum() <= 0:
        raise ValueError('Choose at least one positive weight')
    group['rating'] = (pct @ weights / weights.sum()).round(1)
    group['place'] = group.rating.rank(method='min', ascending=False).astype(int)
    return group, rates, pct
