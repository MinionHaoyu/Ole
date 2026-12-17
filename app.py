"""Olé! shared Dash application."""
from pathlib import Path

from dash import Dash, Input, Output, ctx, dcc, html
from flask import send_from_directory

from modules.football import app as football
from modules.boxing import app as boxing

app = Dash(__name__, title="Olé! · Sports Almanac", suppress_callback_exceptions=True,
           external_scripts=["/football-assets/football.js"],
           external_stylesheets=["/boxing-assets/boxing.css", "/football-assets/football.css"])
server = app.server
routes = {"/": "Home", "/football": "Football", "/boxing": "Boxing"}


@server.get("/boxing-assets/boxing.css")
def boxing_css():
    return send_from_directory(Path(boxing.__file__).parent / "assets", "boxing.css")


@server.get("/football-assets/<path:name>")
def football_assets(name):
    return send_from_directory(Path(football.__file__).parent / "assets", name)


@server.get("/healthz")
def health():
    if not boxing.DB.is_file():
        return {"status": "no boxing snapshot"}, 503
    data, stamp = boxing.query([0, 100], "All", None)
    return {"ranked": len(data), "snapshot": stamp}, 503 if data.empty else 200


def card(sport, number, tone):
    return dcc.Link([
        html.Span([f"Section {number}", html.I()], className="serial eyebrow"),
        html.Span(className="mini ring" if sport == "Boxing" else "mini"),
        html.Span([sport, html.Span("→", **{"aria-hidden": "true"})], className="caption")
    ], href="/" + sport.lower(), className="leaf section", style={"--tone": tone})


def home():
    return html.Main([
        html.Div([
            html.Div([
                html.Div("Olé!   /   Sports almanac", className="eyebrow"),
                html.H1([html.Span("Every athlete."), " ", html.Span("Every stat."), " ",
                         html.Span("Your call.", className="script")])
            ]),
            html.Div([html.I(), "Vol. 01"], className="edition eyebrow")
        ], className="mast leaf"),
        html.Div([card("Football", "01", "#23604a"), card("Boxing", "02", "#99253b")],
                 className="pair"),
        html.Details([
            html.Summary([html.Img(src="/assets/guide.jpg", alt=""), "How to read the rankings"]),
            html.P("Choose Boxing to explore world champions. Filter by divisions won or points, "
                   "then search a name to see how five measures contribute to the score. "
                   "Choose Football to compare Premier League players by position and adjust rating weights. Each sport ranks its own athletes.")
        ], className="leaf details")
    ], className="home")


app.layout = html.Div([
    dcc.Location(id="url", refresh=False),
    html.Header([
        dcc.Link(html.Img(id="mark", alt="Olé! Home"), href="/", className="logo"),
        html.Nav([dcc.Link(name, href=path, id="nav-" + name) for path, name in routes.items()]),
        html.Div([
            html.Button([html.I(className="swatch"), "Wood"], id="wood"),
            html.Button([html.I(className="swatch plain"), "Paper"], id="paper")
        ], className="theme", role="group", **{"aria-label": "Surface"})
    ]),
    html.Div(id="page")
], id="ole-desk", **{"data-finish": "Wood"})


@app.callback(Output("ole-desk", "data-finish"), Output("wood", "aria-pressed"),
              Output("paper", "aria-pressed"), Input("wood", "n_clicks"), Input("paper", "n_clicks"))
def surface(wood, paper):
    if ctx.triggered_id == "paper":
        return "Paper", "false", "true"
    return "Wood", "true", "false"


@app.callback(Output("page", "children"), Output("mark", "src"),
              *[Output("nav-" + name, "className") for name in routes.values()],
              Input("url", "pathname"))
def route(path):
    path = (path or "").rstrip("/") or "/"
    if path == "/":
        page = home()
    elif path == "/football":
        page = football.layout()
    elif path == "/boxing":
        page = boxing.layout()
    else:
        page = html.Main(html.Section([
            html.Div("404", className="eyebrow"),
            html.H1("Page not found"),
            html.P("Check the address."),
            dcc.Link("Explore boxing →", href="/boxing")
        ], className="leaf notice"), className="home")
    logo = routes.get(path, "Home").lower()
    return page, f"/assets/{logo}.svg", *["active" if path == url else "" for url in routes]


football.register_callbacks(app)
boxing.register_callbacks(app)

if __name__ == "__main__":
    app.run()
