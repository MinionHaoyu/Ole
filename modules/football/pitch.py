"""Plot ESPN shot locations without inferring touch or tracking data."""
from contextlib import closing
import sqlite3
import unicodedata

import numpy as np
import pandas as pd
import plotly.graph_objects as go

from .shots import SHOT_DB

CLUBS = {'MCI': 'Manchester City', 'MUN': 'Manchester United', 'BOU': 'AFC Bournemouth',
         'BHA': 'Brighton & Hove Albion', 'NFO': 'Nottingham Forest', 'TOT': 'Tottenham Hotspur'}


def normalize(name):
    return ''.join(c for c in unicodedata.normalize('NFKD', name).lower() if c.isalnum())


def samples(player, meta):
    if not SHOT_DB.exists():
        return {}
    with closing(sqlite3.connect(SHOT_DB.as_uri()+'?mode=ro', uri=True)) as conn:
        shots = pd.read_sql('SELECT * FROM football_shots WHERE start=? AND end=?',
                            conn, params=[meta.week_start, meta.week_end])
    if shots.empty:
        return {}
    club = shots[shots.club == CLUBS.get(player.abbr, player.club)]
    individual = club[club.player.map(normalize) == normalize(player['name'])]
    groups = {'Player': individual, 'Club': club, 'League': shots}
    return {f'{label} · {len(rows)}': rows for label, rows in groups.items() if len(rows)}


def surfaces(shots):
    # Rotate so both teams attack upwards. Use a 10 × 10 grid over the display.
    low = min(50, int(shots.x.min()))
    grid, _, _ = np.histogram2d(shots.x, shots.y, bins=10, range=((low, 100), (0, 100)))
    x = np.arange(.5, 100, 1)
    y = np.linspace(low, 100, 80)
    # Gaussian kernel in normalized pitch coordinates. Sum each shot to unit mass.
    dx = (x[None, :] - shots.y.to_numpy()[:, None]) / 5
    dy = (y[None, :] - shots.x.to_numpy()[:, None]) / 3
    horizontal, vertical = np.exp(-.5*dx**2), np.exp(-.5*dy**2)
    density = (vertical / vertical.sum(axis=1, keepdims=True)).T @ (
        horizontal / horizontal.sum(axis=1, keepdims=True))
    return low, grid, x, y, density


def pitch(groups):
    fig = go.Figure()
    colors = [[0,'#225845'], [.22,'#409666'], [.5,'#eed975'], [.8,'#f59444'], [1,'#db4438']]
    for n, shots in enumerate(groups.values()):
        low, grid, x, y, density = surfaces(shots)
        goal = shots.outcome.str.startswith(('Goal', 'Penalty - Scored'))
        fig.add_scatter(x=shots.y, y=shots.x, mode='markers', visible=n == 0,
                        marker=dict(size=10, color=np.where(goal, '#ffd04b', '#ffffff'),
                                    opacity=.85, line=dict(width=1, color='#413822')),
                        customdata=shots[['player', 'minute', 'outcome', 'club']].values,
                        hovertemplate='%{customdata[0]} · %{customdata[1]}<br>%{customdata[2]} · %{customdata[3]}<extra></extra>')
        fig.add_heatmap(z=grid, x0=5, dx=10, y0=low+(100-low)/20, dy=(100-low)/10,
                        colorscale=colors, visible=False, showscale=False, xgap=1, ygap=1,
                        hovertemplate='%{z} shots in cell<extra></extra>')
        fig.add_heatmap(z=density, x=x, y=y, colorscale=colors, visible=False, showscale=False,
                        hovertemplate='Density: %{z:.3f} shots / pixel<extra></extra>')
    labels = ['Shots', 'Grid', 'Heat']
    menus = [dict(label=f'{key} · {label}', method='update',
                  args=[{'visible': [j == 3*i+k for j in range(len(fig.data))]},
                        {'yaxis.range': [min(50, int(groups[key].x.min())), 102]}])
             for i, key in enumerate(groups) for k, label in enumerate(labels)]
    fig.update_layout(plot_bgcolor='#225845', paper_bgcolor='rgba(0,0,0,0)', showlegend=False,
                      margin=dict(t=55, l=5, r=5, b=5), height=350,
                      updatemenus=[dict(buttons=menus, x=0, y=1.17, xanchor='left', yanchor='top')],
                      xaxis=dict(range=[0,100], visible=False, fixedrange=True),
                      yaxis=dict(range=[min(50,int(next(iter(groups.values())).x.min())),102],
                                 visible=False, fixedrange=True))
    for left, bottom in [(20.4, 84.3), (36.5, 94.75), (44.6, 100)]:
        fig.add_shape(type='rect', x0=left, x1=100-left, y0=bottom, y1=102 if bottom==100 else 100,
                      line=dict(color='rgba(255,255,255,.65)', width=1.5))
    fig.add_shape(type='line', x0=0, x1=100, y0=100, y1=100, line_color='white')
    return fig
