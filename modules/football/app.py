"""Scouting room for the shared Olé! Dash app."""
from contextlib import closing
import json
import sqlite3

from dash import Input, Output, State, ctx, dcc, html, no_update
import pandas as pd
import plotly.graph_objects as go

from .analysis import AXES, LABELS, rank
from .data_pipeline import DB
from .pitch import samples, pitch

ROLES = {
    'ST': ('Strikers', 50, 12), 'LW': ('Left wingers', 17, 25),
    'RW': ('Right wingers', 83, 25), 'CM': ('Central midfielders', 50, 32),
    'DM': ('Defensive midfielders', 50, 51), 'LB': ('Left backs', 17, 63),
    'RB': ('Right backs', 83, 63), 'CB': ('Centre backs', 50, 70),
    'GK': ('Goalkeepers', 50, 89)
}
COLORS = dict(zip('ARS AVL BOU BRE BHA CHE COV CRY EVE FUL HUL IPS LEE LIV MCI MUN NEW NFO TOT SUN'.split(),
                  'c53032 862b4f a92430 ce3041 2263ad 214aa0 427898 244893 23479e 343637 9a610e 2253ac 886a13 b5122b 387799 b5292f 343637 c72834 27355e b5233a'.split()))
RED, GREEN = '#99253b', '#23604a'


def snapshot():
    with closing(sqlite3.connect(DB.as_uri() + '?mode=ro', uri=True)) as db:
        return (pd.read_sql('SELECT * FROM football_players', db, index_col='id'),
                pd.read_sql('SELECT * FROM football_meta', db).iloc[0])


def board():
    return html.Div([
        html.Div([html.Div(className='fb-circle'), html.Div(className='fb-box'),
                  html.Div(className='fb-box bottom')], className='fb-markings'),
        *[html.Button([html.Span(className='fb-toy'), html.B(key)],
                      style={'left': f'{x}%', 'top': f'{y}%', '--col': f'{i%3*40}%',
                             '--row': f'{i//3*50}%'},
                      title=label, id='football-'+key, **{'aria-label': label})
          for i, (key, (label, x, y)) in enumerate(ROLES.items())]
    ], className='fb-board')


def dropdown(key, options, value):
    return dcc.Dropdown(options=options, value=value, clearable=False, searchable=False,
                        id='football-'+key)


def layout():
    if not DB.is_file():
        return html.Main(html.Section([html.H1('Football'), html.P('Premier League snapshot unavailable.')],
                                      className='leaf notice'), className='home')
    players, meta = snapshot()
    return html.Main([
        dcc.Store(id='football-role', data='ST'), dcc.Store(id='football-open'),
        html.Section([
            html.Div([html.Div('Section 01  /  The scouting room', className='eyebrow'),
                      html.H1('Football')]),
            html.Strong(['Premier League', html.Span(meta.season)]),
            dcc.Dropdown(id='football-search', placeholder='Search a player…',
                         options=[{'label': f'{p["name"]} · {p.role}', 'value': i}
                                  for i, p in players.sort_values('name').iterrows()])
        ], className='leaf fb-head'),
        html.Div([html.Aside([board(), html.P('Select a position to explore the league.')],
                             **{'aria-label': 'Choose a position'}),
                  html.Section([
                      html.Div(id='football-title'),
                      html.Div([dropdown('sort', {'rating':'Olé! Rating', 'minutes':'Minutes',
                                                   'first':'Primary stat', 'total_points':'FPL points'}, 'rating'),
                                dropdown('minimum', [{'label': f'{v}+ min', 'value':v} for v in [90, 450, 900, 1350, 1800]], 450),
                                dropdown('units', {'rate':'Per 90', 'sum':'Totals'}, 'rate'),
                                html.Button('Reset', id='football-reset')], className='fb-filters'),
                      html.Details([html.Summary('Rating weights'),
                                    html.P('Weights apply to per-90 percentiles within this position and minutes filter. Lower goals conceded ranks higher. Ties share a rank. Switching positions resets the weights.'),
                                    html.Div([html.Label([html.Span(id=f'football-label{i}'),
                                              dcc.Slider(0, 5, 1, value=1, updatemode='drag', id=f'football-w{i}')])
                                              for i in range(6)], className='fb-sliders'),
                                    html.Button('Equal weights', id='football-equal')]),
                      html.Div([
                          html.Div(id='football-results'),
                          html.Footer([html.A('Fantasy Premier League', href='https://fantasy.premierleague.com/help/faqs'),
                                       f' · {meta.fixtures} matches · Updated {meta.updated[:10]} UTC',
                                       html.P('Players with 90+ minutes and an assigned role. FPL forwards and keepers use ST and GK. Other positions are editorial. Last 5 shows club results, oldest first. BPS is the latest recorded Fantasy Bonus Points System score. CBI counts clearances, blocks and interceptions.')])
                      ], className='fb-scroll', tabIndex=0, role='region',
                         **{'aria-label': 'Player list'})
                  ], className='leaf fb-sheet')], className='fb-columns')
    ], id='football-room')


def chart(fig, height=270):
    fig.update_layout(template='plotly_white', paper_bgcolor='rgba(0,0,0,0)',
                      plot_bgcolor='rgba(0,0,0,0)', font_color='#37382e',
                      margin=dict(t=15, b=44, l=48, r=18), height=height, showlegend=False)
    return dcc.Graph(figure=fig, config={'displayModeBar': False}, responsive='auto',
                     style={'minWidth': 0})


def radar(values, raw, medians):
    fig = go.Figure()
    for series, color in [([50]*6, '#878778'), (values.tolist(), RED)]:
        fig.add_trace(go.Scatterpolar(
            r=series + series[:1], theta=[LABELS[k] for k in values.index] + [LABELS[values.index[0]]],
            line=dict(color=color, dash='dot' if color != RED else 'solid'),
            mode='lines+markers' if color == RED else 'lines',
            fill='toself' if color == RED else 'none', fillcolor='rgba(153,37,59,.18)',
            customdata=[[raw[k], medians[k]] for k in [*values.index, values.index[0]]],
            hoverinfo='skip' if color != RED else None,
            hovertemplate=('%{theta} · %{r:.0f} percentile<br>Per 90: %{customdata[0]:.2f}'
                           '<br>Median: %{customdata[1]:.2f}<extra></extra>') if color == RED else None))
    fig.update_layout(polar=dict(bgcolor='rgba(0,0,0,0)', radialaxis=dict(range=[0,100],
                      showticklabels=False, dtick=25), angularaxis=dict(rotation=90,
                      direction='clockwise', tickfont_size=10)))
    graph = chart(fig, 220)
    fig.update_layout(margin=dict(l=54, r=54, t=22, b=22))
    return graph


def report(group, rates, pct, i, meta):
    p = group.loc[i]
    axes = list(rates.columns)
    log = json.loads(p.log)
    trend = go.Figure(go.Scatter(x=[x[:10] for x, _ in log], y=[y for _, y in log],
                      text=[x for x, _ in log], mode='lines+markers', line_color=RED,
                      hovertemplate='%{text}<br>%{y} BPS<extra></extra>'))
    trend.update_layout(xaxis_title='Match date', yaxis_title='BPS')
    x, y = ('saves', 'goals_conceded') if p.role == 'GK' else (
        ('expected_goals','goals_scored') if p.role == 'ST' else tuple(axes[:2]))
    scatter = go.Figure(go.Scatter(x=rates[x], y=rates[y], mode='markers', text=group['name'],
                        marker=dict(size=[13 if j == i else 8 for j in group.index],
                                    color=[RED if j == i else GREEN for j in group.index]),
                        hovertemplate='%{text}<br>%{x:.2f}, %{y:.2f}<extra></extra>'))
    scatter.update_layout(xaxis_title=LABELS[x]+' / 90', yaxis_title=LABELS[y]+' / 90')
    bars = go.Figure(go.Bar(x=pct.loc[i].tolist(), y=[LABELS[k] for k in axes],
                            orientation='h', marker_color=GREEN))
    bars.add_vline(x=50, line_dash='dot')
    bars.update_layout(xaxis_range=[0,100], xaxis_title='Percentile', yaxis_automargin=True)
    groups = samples(p, meta)
    spatial = html.Div([html.H3(f'Shot locations · GW {meta.week}'),
                        dcc.Graph(figure=pitch(groups), config={'displayModeBar': False}),
                        html.Small('ESPN · Attack ↑ · Yellow marks goals. Grid shows counts. Heat shows smoothed shot density, brightest at the peak of each selection.'),
                        None if any(k.startswith('Player') for k in groups) else
                        html.P('No matching player shots. Showing a wider sample.')]) if groups else None
    return html.Dialog([html.Button('Close ×', className='fb-close'), html.H2(p['name']),
                        html.P(f'{p.club} · {p.role} · {len(group)} eligible players · Olé! {p.rating:.1f}'),
                        html.Div([spatial, html.Div([html.H3('Match performance'), chart(trend) if log else 'No BPS records']),
                                  html.Div([html.H3('Position peers · selected in red'), chart(scatter)]),
                                  html.Div([html.H3('Profile vs median'), chart(bars)]),
                                  html.Div([html.H3('Match log · BPS'), *[html.P([label, html.B(score)])
                                            for label, score in reversed(log)]], className='fb-log')],
                                 className='fb-plots')])


def profile(group, rates, pct, i, unit, meta):
    p = group.loc[i]
    values = rates.loc[i] if unit == 'rate' else p
    return html.Div([
        html.Div([html.Img(src='/football-assets/avatar.svg', alt=''), html.H3(p['name']),
                  html.Div(f'{p.region or "—"} · {p.role}'), html.Div(p.club),
                  html.B(f'{p.minutes:,} min · {p.starts} starts')]),
        html.Div([radar(pct.loc[i], rates.loc[i], rates.median()), html.Small('Percentiles · dotted median')]),
        html.Div([html.B('Per 90' if unit == 'rate' else 'Totals'),
                  *[html.P([LABELS[k], html.B(f'{values[k]:.2f}' if unit == 'rate' else f'{values[k]:g}')])
                    for k in rates.columns],
                  html.Button('Detailed Statistics ↗', className='fb-more')]),
        report(group, rates, pct, i, meta)
    ], className='fb-profile')


def row(i, p, opened, extra):
    log = json.loads(p.log)
    return html.Button([
        html.Span([html.Small(f'{int(p.place):02}'), html.Span([p['name'], extra])]),
        html.Span(int(p.age) if pd.notna(p.age) else '—'),
        html.Span([html.I(p.abbr, style={'background': '#'+COLORS.get(p.abbr, '23604a')}), html.Span(p.club)]),
        html.Span([html.I(r, className='fb-'+r, title=match) for r, match in json.loads(p.form)]),
        html.Span(log[-1][1] if log else '—', title=log[-1][0] if log else 'No BPS record'),
        html.B(f'{p.rating:.1f}'), html.Span('−' if opened else '+')
    ], className='fb-row', **{'data-player': str(i), 'aria-expanded': str(opened).lower()})


def register_callbacks(app):
    @app.callback(Output('football-role', 'data'), Output('football-open', 'data'),
                  Output('football-minimum', 'value'), Output('football-search', 'value'),
                  Output('football-sort', 'value'), Output('football-units', 'value'),
                  *[Input('football-'+r, 'n_clicks') for r in ROLES],
                  Input('football-reset', 'n_clicks'), Input('football-search', 'value'),
                  State('football-minimum', 'value'), prevent_initial_call=True)
    def select(*args):
        key = ctx.triggered_id.removeprefix('football-')
        if key == 'reset':
            return 'ST', None, 450, None, 'rating', 'rate'
        if key == 'search':
            player, minimum = args[-2:]
            if not player:
                return (no_update,)*6
            p = snapshot()[0].loc[player]
            return p.role, player, minimum if p.minutes >= minimum else 90, None, no_update, no_update
        return key, None, no_update, None, no_update, no_update

    @app.callback(*[Output('football-w'+str(j), 'value') for j in range(6)],
                  Input('football-role', 'data'), Input('football-equal', 'n_clicks'),
                  Input('football-reset', 'n_clicks'))
    def reset_weights(*_):
        return [1]*6

    @app.callback(Output('football-title', 'children'), Output('football-results', 'children'),
                  *[Output('football-'+r, 'aria-pressed') for r in ROLES],
                  *[Output(f'football-label{j}', 'children') for j in range(6)],
                  Input('football-role', 'data'), Input('football-open', 'data'),
                  Input('football-minimum', 'value'), Input('football-sort', 'value'),
                  Input('football-units', 'value'),
                  *[Input(f'football-w{j}', 'value') for j in range(6)])
    def render(role, selected, minimum, sort, unit, *weights):
        axes = AXES[role].split()
        data, meta = snapshot()
        group, rates, pct = rank(data, role, minimum, weights if sum(weights) else [1]*6)
        title = html.H2([ROLES[role][0], html.Small(f'{len(group)} players')])
        content = []
        if not sum(weights):
            content.append(html.P('Choose a positive weight. Showing equal weights for now.'))
        if group.empty:
            content.append(html.P('No players meet this threshold. Lower the minutes or choose Reset.'))
        else:
            group['first'] = rates.iloc[:, 0] if unit == 'rate' else group[axes[0]]
            if sort == 'first':
                content.append(html.Small('Sorted by ' + LABELS[axes[0]] +
                                          (' per 90' if unit == 'rate' else ' total')))
            group = group.sort_values([sort, 'name'], ascending=[False, True])
            content.append(html.Div([html.Span(s) for s in ['#   Player', 'Age', 'Club', 'Last 5', 'BPS', 'Olé!', '']],
                                    className='fb-row fb-th'))
            for i, p in group.iterrows():
                label = LABELS[axes[0]] + (' / 90' if unit == 'rate' else '') if sort == 'first' else (
                    'Minutes' if sort == 'minutes' else 'FPL pts')
                extra = None if sort == 'rating' else html.Small(f'{label} · {p[sort]:.2f}')
                content.append(row(i, p, i == selected, extra))
                if i == selected:
                    content.append(profile(group, rates, pct, i, unit, meta))
        return (title, content, *[str(r == role).lower() for r in ROLES],
                *[f'{LABELS[k]} · {w / sum(weights):.0%}' if sum(weights) else LABELS[k]
                  for k, w in zip(axes, weights)])
