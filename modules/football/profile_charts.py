"""Scouting report visuals for the six role measures."""
from math import cos, radians, sin, sqrt
from urllib.parse import quote

from dash import html
import plotly.graph_objects as go

from .analysis import RATIOS, LABELS

RED, GREEN = '#9b2941', '#23604a'
FONT = '"Helvetica Neue", Arial, sans-serif'
NAMES = dict(LABELS, shot_pct='Shot accuracy', conversion='Conversion',
             expected_goals='Expected goals', expected_assists='Expected assists',
             dribbles='Take-ons won', accurate_crosses='Accurate crosses',
             pass_pct='Pass accuracy', completed='Passes completed', duel_pct='Duels won',
             cross_pct='Cross accuracy', save_pct='Save rate', long_pct='Long pass accuracy',
             goals_conceded='Goals conceded')


def formatted(k, value):
    return f'{value:.1f}%' if k in RATIOS else f'{value:.2f}'


def metric_label(k):
    return NAMES[k] + (' (%)' if k in RATIOS else ' / 90')


def sector_radius(percentile):
    """Map a percentile to its fraction of the visible annular sector area."""
    return sqrt(10**2 + (99**2 - 10**2) * percentile / 100)


def rose(rates, pct, selected):
    """Areas represent position percentiles. Labels retain the metric units."""
    def point(angle, radius):
        return f'{100+sin(radians(angle))*radius:.3f},{100-cos(radians(angle))*radius:.3f}'

    paths = []
    labels = []
    for idx, k in enumerate(rates.index):
        value = formatted(k, rates[k])
        start = idx * 60
        for radius, color in [(99, '#413c3b'), (sector_radius(pct[k]), '#ee94a3')]:
            paths.append(f'<path d="M100,100 L{point(start, radius)} A{radius},'
                         f'{radius} 0 0,1 {point(start+60, radius)} Z" fill="{color}"/>')
        caption = f'{metric_label(k)} · {value} · Percentile {pct[k]:.1f}'
        labels.append(html.Button([html.Strong(value), html.Span(NAMES[k])],
                      className=f'fb-slice s{idx}', title=caption,
                      **{'data-metric':k, 'aria-label':caption, 'aria-pressed':str(k == selected).lower()}))
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200">'
           '<g stroke="#242120" stroke-width="1.65" stroke-linejoin="round">'
           + ''.join(paths) + '</g><circle cx="100" cy="100" r="10" fill="#242120"/>'
           '<circle cx="100" cy="100" r="99" fill="none" stroke="#796d68" stroke-width=".7"/></svg>')
    return html.Div([html.Img(src='data:image/svg+xml,'+quote(svg), alt=''), *labels],
                    className='fb-wheel')


def appearance_series(rows, metric):
    """Raw counts per appearance, or a ratio for that appearance only."""
    if metric not in RATIOS:
        return rows[metric].astype(float)
    if metric == 'duel_pct':
        made, attempts = rows.won, rows.won + rows.lost
    elif metric == 'save_pct':
        made, attempts = rows.saves, rows.saves + rows.goals_conceded
    else:
        num, den = {'shot_pct':('on_target','shots'), 'conversion':('goals_scored','shots'),
                    'pass_pct':('completed','passes'), 'cross_pct':('accurate_crosses','crosses'),
                    'long_pct':('long_completed','long_balls')}[metric]
        made, attempts = rows[num], rows[den]
    return made.mul(100).div(attempts.where(attempts.gt(0)))


def style_chart(fig, height, **margins):
    fig.update_layout(template='plotly_white', paper_bgcolor='rgba(0,0,0,0)',
                      plot_bgcolor='rgba(0,0,0,0)', font=dict(family=FONT, color='#393933', size=12),
                      height=height, margin=dict(l=34,r=12,t=10,b=30) | margins,
                      showlegend=False, hoverlabel=dict(font_family=FONT, font_size=13),
                      hovermode='closest')
    fig.update_xaxes(fixedrange=True, showgrid=False, zeroline=False)
    fig.update_yaxes(fixedrange=True, gridcolor='#e2ddd1', zeroline=False, nticks=4)
    return fig


def rate_axes(fig, height, **margins):
    style_chart(fig, height, **margins)
    ticks = dict(size=15, weight=650, color='#332f26')
    fig.update_xaxes(tickfont=ticks, ticklabelstandoff=5, automargin=True)
    fig.update_yaxes(tickfont=ticks, ticklabelstandoff=5, automargin=True)
    return fig


def match_form(rows, metric):
    values = appearance_series(rows, metric)
    dates = rows.date.str[:10].tolist()
    text = [f'{d} · {h} v {a}<br>{m} min' for d,h,a,m in zip(dates, rows.home, rows.away, rows.minutes)]
    fig = go.Figure()
    fig.add_bar(x=dates, y=values, text=text, textposition="none", marker_color=GREEN, width=.65,
                hovertemplate='%{text}<br>'+NAMES[metric]+' · %{y:.2f}'+
                ('%' if metric in RATIOS else '')+'<extra></extra>')
    # A marker keeps goalless games distinct from missing data.
    for mask, symbol, label in [(values.eq(0), 'circle', '0'), (values.isna(), 'x', 'Unavailable')]:
        if mask.any():
            fig.add_scatter(x=[d for d,show in zip(dates,mask) if show], y=[0]*int(mask.sum()),
                            text=[t for t,show in zip(text,mask) if show], mode='markers',
                            marker=dict(symbol=symbol,color=GREEN if label=='0' else '#968d80',size=7),
                            cliponaxis=False, hovertemplate='%{text}<br>'+label+'<extra></extra>')
    ticks = sorted({0,len(dates)//2,len(dates)-1})
    fig.update_xaxes(type='category', categoryorder='array', categoryarray=dates,
                     tickvals=[dates[j] for j in ticks], ticktext=[dates[j][5:].replace('-','/') for j in ticks])
    if metric not in RATIOS and not metric.startswith('expected_') and values.max() <= 3:
        fig.update_yaxes(dtick=1)
    fig.update_yaxes(range=[0,105] if metric in RATIOS else [0,max(1,values.max()*1.13)],
                     ticksuffix='%' if metric in RATIOS else '')
    return rate_axes(fig, 150, l=54 if metric in RATIOS else 30, r=25, b=36)


def distribution(series, metric, selected, peer=None):
    fig = go.Figure(go.Histogram(x=series, nbinsx=14, marker_color='#d7b45e',
                    hovertemplate='%{x}<br>%{y} players<extra></extra>'))
    fig.update_layout(bargap=.07)
    fig.add_vline(x=series.at[selected], line_color=RED, line_width=3)
    if peer is not None:
        fig.add_vline(x=series.at[peer], line_color=GREEN, line_width=3, line_dash='dot')
    fig.update_xaxes(nticks=5, ticksuffix='%' if metric in RATIOS else '')
    fig.update_yaxes(rangemode='tozero', tickformat='d', minallowed=0, **({'dtick':1} if len(series)<5 else {}))
    return rate_axes(fig, 146, l=32, r=28, b=36)


def comparisons(group, rates, pct, i, peer, metric, *, report=False):
    """Same Plotly figures for the dashboard and the analysis notebook."""
    polar, bars = go.Figure(), go.Figure()
    labels = [LABELS[k] for k in rates]
    for j, color in [(i, RED), (peer, GREEN)]:
        if j is None:
            continue
        name = group.at[j, 'name']
        values = pct.loc[j, rates.columns].tolist()
        readings = [formatted(k, rates.at[j, k]) for k in rates]
        hover = [f'{metric_label(k)} · {value}' for k, value in zip(rates, readings)]
        polar.add_trace(go.Scatterpolar(r=values+values[:1], theta=labels+labels[:1],
            text=hover+hover[:1], name=name, mode='lines+markers', fill='toself',
            line=dict(color=color, width=2.5), marker_size=5,
            fillcolor='rgba(155,41,65,.14)' if j==i else 'rgba(35,96,74,.14)',
            hovertemplate='%{text}<br>Percentile %{r:.1f}<extra>%{fullData.name}</extra>'))
        bars.add_bar(x=values, y=labels, name=name, orientation='h', marker_color=color,
            customdata=hover, text=readings, textposition='outside',
            cliponaxis=False, textfont=dict(size=12,color=color),
            hovertemplate='%{customdata}<br>Percentile %{x:.1f}<extra>%{fullData.name}</extra>')
    style_chart(polar, 300, l=76,r=76,t=30,b=30)
    polar.update_layout(polar=dict(bgcolor='rgba(0,0,0,0)',
        radialaxis=dict(range=[0,100], showticklabels=False, dtick=25, showline=False, gridcolor='#ded9cc'),
        angularaxis=dict(rotation=90,direction='clockwise',tickfont_size=11, gridcolor='#ded9cc',
                         linecolor='#d7cfc1')))
    style_chart(bars, 334, l=92,r=66,t=6,b=8)
    bars.update_layout(xaxis_range=[0,100], xaxis_dtick=25, xaxis_showgrid=True,
                       xaxis_showticklabels=False, xaxis_ticks='',
                       xaxis_gridcolor='#e2ddd1', yaxis_autorange='reversed', yaxis_showgrid=False,
                       yaxis_automargin=True, yaxis_tickmode='array', yaxis_tickvals=labels,
                       yaxis_ticktext=labels, barmode='group', bargap=.32, bargroupgap=.15,
                       font_size=13)
    dist = distribution(rates[metric], metric, i, peer)
    dist.update_layout(height=264, margin_t=20, margin_b=40)
    if report:
        grid = 'rgba(61,57,44,.23)'
        polar.update_layout(height=268, margin=dict(l=80,r=80,t=29,b=29),
            polar_bgcolor='rgba(186,178,149,.20)', polar_radialaxis_gridcolor=grid,
            polar_radialaxis_showticklabels=True, polar_radialaxis_tickvals=[25, 50, 75, 100],
            polar_radialaxis_ticktext=['25','50','75',''], polar_radialaxis_ticks='',
            polar_radialaxis_tickfont=dict(size=11, color='#4e493e'),
            polar_angularaxis_gridcolor=grid, polar_angularaxis_linecolor='#978f79',
            polar_angularaxis_tickfont=dict(size=13, weight=650, color='#322f27'))
        polar.update_traces(marker=dict(size=7, line=dict(width=1, color='#fff9e8')))
        dist.update_layout(height=268, margin_t=25, margin_b=40, margin_l=54, yaxis_gridcolor=grid,
                           yaxis_title=dict(text=f'Players (n = {len(group)})', standoff=6,
                                            font=dict(size=13, weight=600)), bargap=.09)
        dist.update_traces(marker_color='#94afc1', marker_line_color='#69869c', marker_line_width=1)
        bars.update_layout(margin_l=104, xaxis_gridcolor=grid,
                           yaxis_tickfont=dict(size=14, weight=600), yaxis_ticklabelstandoff=8,
                           bargroupgap=.22, bargap=.26)
        bars.update_traces(textfont=dict(size=14, weight=700), constraintext='none')
    return polar, bars, dist
