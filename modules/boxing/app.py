import os
import sqlite3
from contextlib import closing
import pandas as pd
import plotly.express as px
from dash import Dash, html, dcc, Input, Output
if __package__:
    from .data_pipeline import DB, build, fetch
else:
    from data_pipeline import DB, build, fetch

READ_ONLY = os.getenv("OLE_READ_ONLY") == "1"
paper = "#F9F5E9"
colors = ["#99253B","#23604A","#177BB2","#91650D"]
labels = dict(bcdi="BCDI points", years="Years as champion", defenses="Defenses won",
              group="Divisions", fights="Title fights", name="Champion",
              win_rate="Win rate", finish_rate="Finish rate", divisions="Divisions won")


def query(bounds, group, cid):
    if not DB.exists():
        message = "Data unavailable." if READ_ONLY else "Data unavailable. Select Refresh data."
        return pd.DataFrame(), message
    with closing(sqlite3.connect(DB)) as db:
        db.execute("BEGIN")
        stamp = db.execute("SELECT as_of, updated FROM boxing_meta").fetchone()
        df = pd.read_sql_query("""
            SELECT c.name,s.* FROM boxing_scores s JOIN boxing_champions c ON c.id=s.cid
            WHERE bcdi BETWEEN ? AND ? AND (?='All' OR min(divisions,4)=?)
            AND (? IS NULL OR cid=?) ORDER BY bcdi DESC,c.name""",
            db, params=[*bounds,group,int(group[0]) if group!='All' else 0,cid,cid])
    return df, f"As of {stamp[0]} · updated {stamp[1][11:16]} UTC"


def view(bounds, group, cid, status):
    df, stamp = query(bounds,group or "All",cid)
    summary = f"{stamp}  /  {len(df):,} ranked champions"
    if df.empty:
        return summary, "No matches. Reset filters to see all champions.", [], options()
    scatter = px.scatter(df,x="years",y="defenses",size="fights",color="bcdi",
        hover_name="name",hover_data={"finish_rate":":.1%","divisions":True},
        labels=labels,color_continuous_scale=["#23604A","#F3D575","#99253B"],range_color=[0,100])
    scatter.update_coloraxes(colorbar=dict(orientation="h",y=-.23,yanchor="top",thickness=12))
    charts = [("Tenure and defenses", scatter)]
    if cid is None:
        df["group"] = df.divisions.clip(upper=4).astype(int).astype(str).replace({"4":"4+"})
        top = df.nlargest(10,"bcdi",keep="all").copy()
        top["fighter"] = top.name+" · "+top.cid.astype(str)
        common = dict(labels=labels, color="group",color_discrete_map=dict(zip(["1","2","3","4+"],colors)))
        bar = px.bar(top,x="bcdi",y="fighter",orientation="h",text_auto=".2f",
            hover_data={"win_rate":":.1%","defenses":True},**common)
        bar.update_yaxes(categoryorder="array",categoryarray=top.fighter.tolist()[::-1],title=None)
        hist = px.histogram(df,x="bcdi",nbins=20,**common)
        hist.update_yaxes(title="Champions")
        charts.insert(0, ("Top 10 including ties", bar))
        charts.append(("Score distribution", hist))
    cards = []
    for title, fig in charts:
        fig.update_layout(paper_bgcolor=paper,plot_bgcolor=paper,margin=dict(l=8,r=12,t=12,b=8),
            font_color="#242723",legend=dict(orientation="h",y=-.22),height=420)
        cards.append(html.Section([html.H3(title),dcc.Graph(figure=fig,responsive=True,style={"height":"460px"})]))
    x = df.iloc[0]
    detail = [html.H2(f"{x['name']}  /  {x.bcdi:.2f}"),
              html.P(f"Title record {x.wins}–{x.losses}–{x.draws} (W–L–D)")]
    for key,label,fmt,cap in [("defenses","Defenses","d",25),("win_rate","Wins",".1%",25),
            ("years","Years",".2f",25),("finish_rate","Finishes",".1%",15),("divisions","Divisions",".0f",10)]:
        detail.append(html.Span(f"{label} {x[key]:{fmt}} · {x[key+'_pts']:.2f}/{cap}  "))
    return summary,detail,cards,options()


def options():
    df,_ = query([0,100],"All",None)
    return [] if df.empty else [dict(label=f"{n} · {i}",value=i) for i,n in zip(df.cid,df.name)]


def layout():
    return html.Main([
        html.Strong("OLÉ!   /   BOXING     •     HISTORICAL RECORDS     /     V1.0"),
        html.H1("Boxing Career Dominance Index (BCDI)"),
        html.P("Who sustained dominance in world title fights? Filter Open Boxing records by score and divisions won, or search a champion."),
        html.Div([html.Div(["Champion",dcc.Dropdown(options(),id="boxing-name",placeholder="Search by name")]),
            html.Div(["Divisions won",dcc.Dropdown(["All","1","2","3","4+"],"All",id="boxing-group",clearable=False)]),
            html.Div(["BCDI points",dcc.RangeSlider(0,100,1,value=[0,100],marks={i:str(i) for i in range(0,101,25)},id="boxing-range")]),
            html.Button("Reset filters",id="boxing-reset"),html.Button("Refresh data",id="boxing-fetch",hidden=READ_ONLY)],className="boxing-controls"),
        dcc.Loading(html.Div(id="boxing-status")),html.P(id="boxing-count"),
        html.Div(id="boxing-detail"),html.Div(id="boxing-grid"),
        html.P("Leading match shown above. Points cap at 12 defenses, 85% wins, 10 years, 60% finishes and 4 divisions. Overlapping reigns count once. No contests excluded. Champions without a calculable finish rate are unranked. Only fighters with a recorded champion ID receive credit for a bout. Missing IDs can leave career records incomplete.")],id="boxing-page")


def register_callbacks(app):
    @app.callback(Output("boxing-status","children"),Input("boxing-fetch","n_clicks"),prevent_initial_call=True)
    def refresh(n):
        if READ_ONLY:
            return "This preview uses a saved snapshot."
        try:
            build(fetch())
            return f"Refresh {n} complete."
        except Exception:
            app.logger.exception("Boxing refresh failed")
            return f"Refresh {n} failed. " + ("Showing saved data." if DB.exists() else "Data unavailable.")

    @app.callback(Output("boxing-range","value"),Output("boxing-group","value"),
                  Output("boxing-name","value"),Input("boxing-reset","n_clicks"),prevent_initial_call=True)
    def reset(_):
        return [0,100],"All",None

    app.callback(Output("boxing-count","children"),Output("boxing-detail","children"),
        Output("boxing-grid","children"),Output("boxing-name","options"),
        Input("boxing-range","value"),Input("boxing-group","value"),
        Input("boxing-name","value"),Input("boxing-status","children"))(view)


if __name__ == "__main__":
    app = Dash(__name__,title="Olé! | Boxing")
    app.layout = layout
    register_callbacks(app)
    app.run()



