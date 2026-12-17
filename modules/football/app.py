"""Scouting room for the shared Olé! Dash app."""
from contextlib import closing
import json
import sqlite3

from dash import Input, Output, State, ctx, dcc, html, no_update
import pandas as pd
import plotly.graph_objects as go

from .analysis import AXES, LABELS, RATIOS, EXPOSURE, rank
from .soccer_data import DB
from .badges import source
from .profile_charts import (RED, NAMES, comparisons, distribution, formatted,
                             match_form, metric_label, rose)

ROLES = {
    'ST': ('Strikers', 50, 12), 'LW': ('Left wingers', 17, 25),
    'RW': ('Right wingers', 83, 25), 'CM': ('Central midfielders', 50, 32),
    'DM': ('Defensive midfielders', 50, 51), 'LB': ('Left backs', 17, 63),
    'RB': ('Right backs', 83, 63), 'CB': ('Centre backs', 50, 70),
    'GK': ('Goalkeepers', 50, 89)
}
# (heading, menu label, default ascending)
SORTS = {
    'rating': ('Olé!', 'Olé! Rating', False),
    'place': ('#', 'Rank', True),
    'name': ('Player', 'Player', True),
    'starts': ('Starts', 'Starts', False),
    'club': ('Club', 'Club', True),
    'form_points': ('Last 5', 'Last 5 points', False),
    'minutes': ('Min', 'Minutes', False),
    'first': ('', 'Primary stat', False),
}


def sort_options():
    return {key+suffix: f'{label} {"↑" if asc else "↓"}'
            for key, (_,label,default) in SORTS.items()
            for suffix,asc in [('',default), ('-reverse',not default)]}


def order_roster(group, sort):
    key = sort.removesuffix('-reverse')
    asc = SORTS[key][2] != sort.endswith('-reverse')
    if key == 'form_points':
        points = {'W':3, 'D':1, 'L':0}
        group = group.assign(form_points=group.form.map(
            lambda form: sum(points[result] for result, _ in json.loads(form))))
    columns = list(dict.fromkeys([key,'rating','name']))
    def sort_key(values):
        if values.name == 'name':
            return values.str.normalize('NFKD').str.replace(r'[\u0300-\u036f]', '', regex=True).str.casefold()
        return values

    return group.sort_values(columns, ascending=[asc]+[col == 'name' for col in columns[1:]],
                             key=sort_key)


def roster_header(sort):
    def heading(key):
        text, label, default = SORTS[key]
        active = sort.removesuffix('-reverse') == key
        asc = default != sort.endswith('-reverse')
        target = key + '-reverse' if sort == key else key
        direction = 'ascending' if (default == (target == key)) else 'descending'
        hint = 'Club points over five games (W 3, D 1, L 0)' if key == 'form_points' else label
        return html.Button([text, html.I(('↑' if asc else '↓') if active else '↕',
                                         **{'aria-hidden':'true'})],
                           title=hint, **{'data-sort':target, 'aria-pressed':str(active).lower(),
                           'aria-label':f'Sort by {label}, {direction}'})
    return html.Div([html.Span([heading('place'),heading('name')]),
                     *[html.Span(heading(key)) for key in ('starts','club','form_points','minutes','rating')],
                     html.Span()], className='fb-row fb-th')


def badge(code, label):
    url = source(code)
    return html.Span([html.Em(code, **{'aria-hidden':'true'}),
                      html.Img(src=url, alt='', referrerPolicy='no-referrer') if url else None],
                     title=label, className='fb-badge', **{'aria-label':label, 'role':'img'})


def portrait(player):
    return html.Div([html.Img(src='/football-assets/avatar.svg', alt=''),
                     badge(player.abbr, player.club)], className='fb-portrait')


def snapshot():
    with closing(sqlite3.connect(DB.as_uri() + '?mode=ro', uri=True)) as db:
        return (pd.read_sql('SELECT * FROM football_players', db, index_col='id'),
                pd.read_sql('SELECT * FROM football_meta', db).iloc[0])


def eligible_players(players):
    return pd.concat([rank(players, r, 90, [1]*6)[0] for r in AXES])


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
            html.Strong([badge('PL','Premier League'), 'Premier League', html.Span(meta.season)]),
            dcc.Dropdown(id='football-search', placeholder='Search a player…',
                         options=[{'label': f'{p["name"]} · {p.role}', 'value': i}
                                  for i, p in eligible_players(players).sort_values('name').iterrows()])
        ], className='leaf fb-head'),
        html.Div([html.Aside([board(), html.P('Select a position to explore the league.')],
                             **{'aria-label': 'Choose a position'}),
                  html.Section([
                      html.Div(id='football-title'),
                      html.Div([dropdown('sort', sort_options(), 'rating'),
                                dropdown('minimum', [{'label': f'{v}+ min', 'value':v} for v in [90, 450, 900, 1350, 1800]], 450),
                                dropdown('units', {'rate':'Per 90', 'sum':'Totals'}, 'rate'),
                                html.Button('Reset', id='football-reset')], className='fb-filters'),
                      html.Details([html.Summary('Rating weights'),
                                    html.P('Compare six percentiles within a position and minutes filter. Counts use per 90, percentages keep their original units. Lower goals conceded ranks higher. Ties share a rank. Switching positions resets the weights.'),
                                    html.Div([html.Label([html.Span(id=f'football-label{i}'),
                                              dcc.Slider(0, 5, 1, value=1, updatemode='drag', id=f'football-w{i}')])
                                              for i in range(6)], className='fb-sliders'),
                                    html.Button('Equal weights', id='football-equal')]),
                      html.Div([
                          html.Div(id='football-results'),
                          html.Footer([html.A('Soccer Data', href='https://soccer-data.co/competitions/premier-league'),
                                       f' · {meta.fixtures} matches · Updated {meta.updated[:10]} UTC',
                                       html.P('Choose a player to compare six measures. Positions are editorial. Last 5 shows club results, oldest first. Missing measures and undefined ratios are excluded. Small samples can produce extreme rates.')])
                      ], className='fb-scroll', tabIndex=0, role='region',
                         **{'aria-label': 'Player list'})
                  ], className='leaf fb-sheet')], className='fb-columns')
    ], id='football-room')


DESCRIPTIONS = {
    'expected_goals': 'Shot quality summed over recorded attempts.',
    'expected_assists': 'Estimated assist value, using only appearances with recorded xA.',
    'goals_conceded': 'Team goals allowed in full games with one goalkeeper. Lower is better ↓',
    'clean_sheets': 'Full games with one goalkeeper and no goals allowed.',
    'save_pct': 'Uses only full games with a single goalkeeper. Own goals may affect this estimate.',
    'aerials': 'Aerial contests won. The provider does not report all attempts.',
    'dribbles': 'Successful attempts to take on an opponent.',
    'accurate_crosses': 'Crosses that reached a teammate.',
    'completed': 'Passes that reached a teammate.',
    'key_passes': 'Passes leading to a shot.',
    'recoveries': 'Times the player regained possession.',
    'conversion': 'Percentage of shots that resulted in a goal.',
}


def radar(values, raw, medians, role, count):
    fig = go.Figure()
    labels = [LABELS[k] for k in values.index]
    fig.add_trace(go.Scatterpolar(
        r=values.tolist() + [values.iloc[0]], theta=labels + labels[:1],
        line=dict(color=RED, width=2.2), mode='lines+markers', marker_size=5,
        fill='toself', fillcolor='rgba(153,37,59,.18)', hoverinfo='skip'))
    fig.update_layout(polar=dict(bgcolor='rgba(0,0,0,0)', radialaxis=dict(range=[0,100],
                      showticklabels=False, dtick=25), angularaxis=dict(rotation=90,
                      direction='clockwise', tickfont_size=10)))
    fig.update_layout(template='plotly_white', paper_bgcolor='rgba(0,0,0,0)',
                      showlegend=False, height=220)
    graph = dcc.Graph(figure=fig, config={'displayModeBar':False})
    fig.update_layout(margin=dict(l=70, r=70, t=22, b=22))
    graph.config['staticPlot'] = True
    cards = []
    for key in values.index:
        title = 'Chance Creation' if key == 'expected_assists' else LABELS[key]
        formula = RATIOS[key] + ' × 100' if key in RATIOS else (
            LABELS[key] + (' ÷ covered minutes × 90' if key in EXPOSURE else ' ÷ minutes × 90'))
        cards.append(dict(title=title, formula=formula, unit='%' if key in RATIOS else '/ 90',
                          description=DESCRIPTIONS.get(key, 'Recorded by Soccer Data.'),
                          player=f'{raw[key]:.2f}', median=f'{medians[key]:.2f}',
                          percentile=f'{values[key]:.0f}', cohort=f'{ROLES[role][0]} · {count} eligible · Soccer Data'))
    return html.Div(graph, className='fb-radar', **{'data-cards': json.dumps(cards)})


def coverage_note(p, axes):
    return ' · '.join(f'{LABELS[k]} based on {int(p[EXPOSURE[k]])} min'
                      for k in axes if k in EXPOSURE and p[EXPOSURE[k]] != p.minutes)


def graph(figure):
    return dcc.Graph(figure=figure, config={'displayModeBar':False, 'scrollZoom':False},
                     style={'minWidth':0})


def chart_title(text):
    return html.H3(html.Span(text), className='fb-chart-title')


def comparison_panels(group, rates, pct, selected, peer, metric):
    players = (selected, peer)
    polar, bars, dist = comparisons(group, rates, pct, selected, peer, metric, report=True)

    def legend(values=False, crests=False):
        items = []
        for j, style in zip(players, ('fb-red', 'fb-green')):
            name = group.at[j, 'name']
            text = formatted(metric, rates.at[j, metric]) if values else name
            crest = badge(group.at[j,'abbr'], group.at[j,'club']) if crests else None
            items.append(html.B([crest, text], className=style, title=name,
                                **{'aria-label': f'{name} · {text}' if values else name}))
        if values:
            items.insert(1, html.Span('Median ' + formatted(metric, rates[metric].median())))
        return html.Div(items, className='fb-legend')

    def panel(title, note, figure, footer):
        return html.Div([
            html.Div([chart_title(title), html.Span(note)], className='fb-titleline'),
            graph(figure), footer
        ], className='fb-chart')

    return [panel('Player profiles', 'Percentile · 0–100', polar, legend(crests=True)),
            panel('Distribution', metric_label(metric), dist, legend(values=True)),
            html.Div([html.Div([chart_title('Head-to-head'), legend()], className='fb-titleline'),
                      graph(bars)], className='fb-chart fb-wide')]


def personal(group, rates, pct, i, metric):
    with closing(sqlite3.connect(DB.as_uri() + '?mode=ro', uri=True)) as db:
        rows = pd.read_sql("""SELECT a.*, m.date, m.home, m.away
                              FROM football_appearances a JOIN football_matches m USING(match_id)
                              WHERE a.player_id=? ORDER BY m.date, m.match_id""", db, params=[i])
    p = group.loc[i]
    value = formatted(metric, rates.at[i,metric])
    median = formatted(metric, rates[metric].median())
    season = (formatted(metric, p[metric]) if metric in RATIOS else f'{p[metric]:g}')
    return [
        html.Div([chart_title('Season profile'), html.Div('Per 90 or % · Select a sector', className='fb-muted'),
                  rose(rates.loc[i], pct.loc[i], metric), html.Div(f'Pink area shows percentile among {len(group)} {ROLES[p.role][0].lower()}.',
                                  className='fb-wheel-note')], className='fb-rose'),
        html.Div([
            html.Section([html.Div([chart_title(NAMES[metric]), html.Strong(season)], className='fb-titleline'),
                          html.Div(f'{len(rows)} appearances · '+('Match percentages' if metric in RATIOS else 'Match totals')+
                                   ' · ● zero · × unavailable', className='fb-muted'),
                          graph(match_form(rows,metric))]),
            html.Section([html.Div([chart_title(metric_label(metric)),
                                    html.Strong([html.Small('Percentile '),f'{pct.at[i,metric]:.0f}'])], className='fb-titleline'),
                          html.Div([html.B(f'Player {value}', className='fb-red'),
                                    f'  ·  Median {median}  ·  {len(group)} players'], className='fb-muted'),
                          graph(distribution(rates[metric], metric, i)),
                          html.Div('Bar height counts players. The red line marks this player.'+
                                   (' Lower is better.' if metric=='goals_conceded' else ''),className='fb-muted')])
        ], className='fb-breakdown')]


def report(group, rates, i, meta):
    p = group.loc[i]
    peers = group.drop(index=i).sort_values('rating', ascending=False)
    other = peers.index[0] if len(peers) else None
    tabs = [{'label':'Player stats', 'value':'stats'},
            {'label':'Compare players', 'value':'compare', 'disabled':other is None}]
    return html.Dialog([
        html.Div([portrait(p),
                  html.Div([html.H2(p['name'], id='football-report-title'),
                            html.Div(f'{p.club}  ·  {p.role}  ·  Premier League {meta.season}')]),
                  *[html.Div([html.Small(label),html.Strong(value)],className='fb-kpi') for label,value in
                    [('Minutes',f'{p.minutes:,}'), ('Position rank',f'{int(p.place)} / {len(group)}'),
                     ('Olé! Rating',f'{p.rating:.1f}')]],
                  html.Button('×',className='fb-close',**{'aria-label':'Close player report'})],
                 className='fb-bio'),
        html.Div([dcc.RadioItems(tabs,'stats',id='football-view',className='fb-tabs'),
                  html.Div([html.Label('Compare with',htmlFor='football-peer'),
                            dcc.Dropdown(options=[dict(label=name, value=j) for j,name in peers.name.items()],
                                         value=other, clearable=False, disabled=other is None,
                                         id='football-peer',placeholder='No other eligible player')],
                           id='football-peer-field',hidden=True),
                  html.Div([html.Label('Measure',htmlFor='football-metric'),
                            dropdown('metric',{k:metric_label(k) for k in rates}, rates.columns[0])])],
                 className='fb-controls'),
        html.Div(id='football-comparisons',className='fb-panels'),
        html.Div([f'Soccer Data  ·  {meta.updated[:10]}  ·  {ROLES[p.role][0]}  ·  {len(group)} eligible',
                  html.Span(coverage_note(p, rates.columns))], className='fb-source')
    ], className='fb-report', **{'aria-labelledby':'football-report-title'})


def profile(group, rates, pct, i, unit, meta):
    p = group.loc[i]
    values = rates.loc[i] if unit == 'rate' else p
    return html.Div([
        html.Div([portrait(p), html.H3(p['name']),
                  html.Div(p.role), html.Div(p.club),
                  html.B(f'{p.minutes:,} min · {p.starts} starts'),
                  html.Div(coverage_note(p, rates.columns))]),
        html.Div([radar(pct.loc[i], rates.loc[i], rates.median(), p.role, len(group)), html.Small('Position percentiles')]),
        html.Div([html.B('Per 90' if unit == 'rate' else 'Totals'),
                  *[html.P([LABELS[k], html.B(f'{values[k]:.1f}%' if k in RATIOS else f'{values[k]:.2f}' if unit == 'rate' else f'{values[k]:g}')])
                    for k in rates.columns],
                  html.Button('Player stats ↗', className='fb-more')]),
        report(group, rates, i, meta)
    ], className='fb-profile')


def row(i, p, opened, extra):
    return html.Button([
        html.Span([html.Small(f'{int(p.place):02}'), html.Span([p['name'], extra])]),
        html.Span(int(p.starts)),
        html.Span([badge(p.abbr,p.club), html.Span(p.club,className='fb-club-name',
                                                  **{'aria-hidden':'true'})]),
        html.Span([html.I(r, className='fb-'+r, title=match) for r, match in json.loads(p.form)]),
        html.Span(int(p.minutes)),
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
            key = sort.removesuffix('-reverse')
            group = order_roster(group, sort)
            content.append(roster_header(sort))
            for i, p in group.iterrows():
                extra = None
                if key == 'first':
                    field = axes[0]
                    label = metric_label(field) if unit == 'rate' else LABELS[field]
                    extra = html.Small(f'{label} · {p["first"]:.2f}')
                elif key == 'form_points':
                    unit_label = 'pt' if p.form_points == 1 else 'pts'
                    extra = html.Small(f'{p.form_points} {unit_label} · last 5')
                content.append(row(i, p, i == selected, extra))
                if i == selected:
                    content.append(profile(group, rates, pct, i, unit, meta))
        return (title, content, *[str(r == role).lower() for r in ROLES],
                *[f'{LABELS[k]} · {w / sum(weights):.0%}' if sum(weights) else LABELS[k]
                  for k, w in zip(axes, weights)])


    @app.callback(Output('football-comparisons','children'), Output('football-peer-field','hidden'),
                  Input('football-view','value'), Input('football-peer','value'),
                  Input('football-metric','value'), Input('football-open','data'),
                  Input('football-minimum','value'))
    def compare(view, peer, metric, selected, minimum):
        data, _ = snapshot()
        if selected not in data.index:
            return [], True
        role = data.at[selected,'role']
        group, rates, pct = rank(data, role, minimum, [1]*6)
        if selected not in group.index or metric not in rates:
            return [], True
        if view != 'compare' or peer not in group.index or peer == selected:
            return personal(group, rates, pct, selected, metric), True
        return comparison_panels(group, rates, pct, selected, peer, metric), False
