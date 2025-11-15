import pandas as pd
from dash import Dash, html, dcc, Input, Output
from dash import dash_table
import plotly.express as px
import base64

# ===============================
# 1. CHARGEMENT ET PRÉPARATION
# ===============================
csv_path = "/Users/cakinmevlut/Desktop/vgsales.csv"

# Lecture robuste du CSV sans suppression de lignes
# 1) On tente avec virgule (CSV standard type Kaggle)
# 2) Si ça plante ou si les colonnes attendues ne sont pas là, on réessaie avec point-virgule
try:
    df = pd.read_csv(csv_path, sep=",", engine="python")
    df.columns = df.columns.str.strip()
    required_cols = {"Name", "Platform", "Year", "Genre", "NA_Sales", "EU_Sales", "JP_Sales", "Other_Sales", "Global_Sales"}
    if not required_cols.issubset(set(df.columns)):
        raise ValueError("Colonnes manquantes avec le séparateur virgule, on réessaie avec point-virgule")
except Exception:
    df = pd.read_csv(csv_path, sep=";", engine="python")
    df.columns = df.columns.str.strip()

# Clean de base
df = df.dropna(subset=["Year"])
df["Year"] = df["Year"].astype(int)

# Conversion robuste des colonnes de ventes en numérique
# On gère les éventuels séparateurs décimaux avec virgule et les espaces parasites
for col in ["NA_Sales", "EU_Sales", "JP_Sales", "Other_Sales", "Global_Sales"]:
    if col in df.columns:
        df[col] = (
            df[col]
            .astype(str)
            .str.replace("\u00a0", "", regex=False)  # espaces insécables éventuels
            .str.replace(" ", "", regex=False)       # espaces classiques
            .str.replace(",", ".", regex=False)      # virgule -> point
        )
        df[col] = pd.to_numeric(df[col], errors="coerce")

# Filtrage 1980–2020
df = df[(df["Year"] >= 1980) & (df["Year"] <= 2020)]

# Filtres dropdown
genres = sorted(df["Genre"].dropna().unique())
platforms = sorted(df["Platform"].dropna().unique())

# Publisher (éditeur)
has_publisher = "Publisher" in df.columns

# ===============================
# 2. DASH APP
# ===============================
app = Dash(__name__)
server = app.server

# Encodage base64 du logo Nintendo depuis le fichier local
logo_path = "/Users/cakinmevlut/Desktop/Nintendo.png"
try:
    with open(logo_path, "rb") as f:
        encoded_logo = base64.b64encode(f.read()).decode("ascii")
    logo_src = f"data:image/png;base64,{encoded_logo}"
except Exception:
    # Si le fichier n'est pas trouvé, on laisse une source vide pour éviter de casser le layout
    logo_src = ""


def kpi_block(title, value):
    return html.Div(
        [
            html.Div(title, style={"fontSize": "12px", "color": "#6b7280", "marginBottom": "4px"}),
            html.Div(value, style={"fontSize": "24px", "fontWeight": "bold", "color": "#111827"}),
        ],
        style={
            "backgroundColor": "white",
            "padding": "16px 18px",
            "borderRadius": "12px",
            "boxShadow": "0 4px 10px rgba(15,23,42,0.12)",
            "flex": "1",
            "margin": "5px",
            "border": "1px solid #e5e7eb",
        },
    )

# Helper pour formater les nombres avec espace comme séparateur de milliers
def format_millions(value, decimals=1):
    """
    Formate un nombre avec espace comme séparateur de milliers, ex : 1234.5 -> '1 234.5'.
    """
    try:
        v = float(value)
    except (TypeError, ValueError):
        return "0"
    s = f"{v:,.{decimals}f}"
    # '1,234.5' -> '1 234.5'
    return s.replace(",", " ")


app.layout = html.Div(
    style={"padding": "25px", "backgroundColor": "#f3f4f6", "fontFamily": "Arial, sans-serif"},
    children=[
        # Logo en haut à gauche
        html.Div(
            [
                html.Img(
                    src=logo_src,
                    style={"height": "120px"},
                ),
            ],
            style={"marginBottom": "10px"},
        ),
        # Titre centré
        html.Div(
            [
                html.H1(
                    [
                        html.Span("Nintendo", style={"color": "#e60012"}),
                        html.Span(" – Analyse stratégique des ventes (1980–2020)"),
                    ],
                    style={
                        "marginBottom": "4px",
                        "color": "#111827",
                        "fontSize": "28px",
                        "fontWeight": "bold",
                        "textAlign": "center",
                    },
                ),
                html.Div(
                    "Dashboard décisionnel pour identifier les opportunités du prochain jeu Nintendo.",
                    style={"color": "#4b5563", "textAlign": "center"},
                ),
            ],
            style={"marginBottom": "25px"},
        ),

        # ==========================
        #  FILTRES (communs à tous les onglets)
        # ==========================
        html.Div(
            style={
                "backgroundColor": "white",
                "padding": "12px 16px",
                "borderRadius": "10px",
                "boxShadow": "0 2px 6px rgba(15,23,42,0.08)",
                "border": "1px solid #e5e7eb",
                "marginBottom": "20px",
            },
            children=[
                html.Div(
                    style={"display": "flex", "gap": "20px"},
                    children=[
                        html.Div(
                            [
                                html.Label("Année", style={"fontWeight": "bold", "fontSize": "12px", "color": "#374151"}),
                                dcc.RangeSlider(
                                    id="year-filter",
                                    min=df["Year"].min(),
                                    max=df["Year"].max(),
                                    value=[df["Year"].min(), df["Year"].max()],
                                    marks={y: str(y) for y in range(1980, 2021, 5)},
                                ),
                            ],
                            style={"flex": 2},
                        ),
                        html.Div(
                            [
                                html.Label("Genre", style={"fontWeight": "bold", "fontSize": "12px", "color": "#374151"}),
                                dcc.Dropdown(
                                    id="genre-filter",
                                    options=[{"label": g, "value": g} for g in genres],
                                    multi=True,
                                    placeholder="Tous les genres",
                                ),
                            ],
                            style={"flex": 1},
                        ),
                        html.Div(
                            [
                                html.Label("Plateforme", style={"fontWeight": "bold", "fontSize": "12px", "color": "#374151"}),
                                dcc.Dropdown(
                                    id="platform-filter",
                                    options=[{"label": p, "value": p} for p in platforms],
                                    multi=True,
                                    placeholder="Toutes les plateformes",
                                ),
                            ],
                            style={"flex": 1},
                        ),
                        html.Div(
                            [
                                html.Label("Métrique des graphiques", style={"fontWeight": "bold", "fontSize": "12px", "color": "#374151"}),
                                dcc.Dropdown(
                                    id="metric-select",
                                    options=[
                                        {"label": "Ventes globales", "value": "Global_Sales"},
                                        {"label": "Ventes Amérique du Nord", "value": "NA_Sales"},
                                        {"label": "Ventes Europe", "value": "EU_Sales"},
                                        {"label": "Ventes Japon", "value": "JP_Sales"},
                                        {"label": "Ventes autres régions", "value": "Other_Sales"},
                                    ],
                                    value="Global_Sales",
                                    clearable=False,
                                ),
                            ],
                            style={"flex": 1},
                        ),
                        html.Div(
                            [
                                html.Label("Périmètre éditeur", style={"fontWeight": "bold", "fontSize": "12px", "color": "#374151"}),
                                dcc.RadioItems(
                                    id="publisher-scope",
                                    options=[
                                        {"label": "Tous", "value": "all"},
                                        {"label": "Nintendo", "value": "nintendo"},
                                        {"label": "Hors Nintendo", "value": "non_nintendo"},
                                    ],
                                    value="all",
                                    labelStyle={"display": "inline-block", "marginRight": "10px"},
                                    style={"fontSize": "13px"},
                                ),
                            ],
                            style={"flex": 1},
                        ),
                    ],
                ),
            ],
        ),

        # ==========================
        #  ONGLETS
        # ==========================
        dcc.Tabs(
            id="tabs",
            value="tab-1",
            style={"borderBottom": "1px solid #e5e7eb"},
            children=[
                dcc.Tab(
                    label="Vue générale",
                    value="tab-1",
                    style={
                        "padding": "10px 20px",
                        "backgroundColor": "#e5e7eb",
                        "borderTopLeftRadius": "8px",
                        "borderTopRightRadius": "8px",
                        "borderBottom": "1px solid #e5e7eb",
                        "color": "#4b5563",
                        "fontWeight": "500",
                    },
                    selected_style={
                        "padding": "10px 20px",
                        "backgroundColor": "white",
                        "borderTopLeftRadius": "8px",
                        "borderTopRightRadius": "8px",
                        "borderBottom": "1px solid white",
                        "borderTop": "3px solid #2563eb",
                        "color": "#111827",
                        "fontWeight": "600",
                    },
                    children=[
                        # KPIs
                        html.Div(
                            id="kpi-row",
                            style={
                                "display": "flex",
                                "gap": "10px",
                                "marginBottom": "25px",
                                "flexWrap": "wrap",
                                "justifyContent": "space-between",
                            },
                        ),
                        # Présentation / storytelling
                        html.Div(
                            id="intro-block",
                            style={
                                "backgroundColor": "white",
                                "padding": "14px 18px",
                                "borderRadius": "10px",
                                "boxShadow": "0 2px 6px rgba(0,0,0,0.08)",
                                "marginBottom": "20px",
                            },
                            children=[
                                html.H3(
                                    "Contexte & objectif",
                                    style={"marginBottom": "8px", "fontSize": "16px", "color": "#111827"},
                                ),
                                html.P(
                                    "Nintendo souhaite lancer un nouveau jeu exclusif et s’appuie sur l’historique des ventes (1980–2020) pour identifier les segments les plus porteurs.",
                                    style={"marginBottom": "6px"},
                                ),
                                html.P(
                                    "Ce dashboard propose une vue d’ensemble du marché : il met en évidence les genres, plateformes, régions et éditeurs qui ont généré le plus de valeur sur la période.",
                                    style={"marginBottom": "12px"},
                                ),
                                html.H4(
                                    "Angles d’analyse",
                                    style={"marginBottom": "6px", "fontSize": "14px", "color": "#111827"},
                                ),
                                html.Ul(
                                    [
                                        html.Li(
                                            "Identifier les couples genre / plateforme qui concentrent historiquement le plus de ventes."
                                        ),
                                        html.Li(
                                            "Comparer la dynamique des genres dans le temps pour repérer ceux qui sont en croissance ou en déclin."
                                        ),
                                        html.Li(
                                            "Mettre en évidence les régions les plus contributrices afin de prioriser les zones de lancement."
                                        ),
                                        html.Li(
                                            "Évaluer la position de Nintendo par rapport au reste du marché pour détecter les segments sous-exploités."
                                        ),
                                    ],
                                    style={"marginBottom": "12px"},
                                ),
                                html.H4(
                                    "À propos de l’analyste",
                                    style={"marginBottom": "6px", "fontSize": "14px", "color": "#111827"},
                                ),
                                html.P(
                                    "Dashboard réalisé par Mevlut Cakin, futur Data Strategist qui transforme les données en levier d’impact stratégique. "
                                    "Étudiant en Master 2 Big Data & Business Intelligence (BIDABI), il se spécialise dans la valorisation, la visualisation et la gouvernance des données.",
                                    style={"marginBottom": "12px"},
                                ),
                                html.H4(
                                    "Comment lire cette vue",
                                    style={"marginBottom": "6px", "fontSize": "14px", "color": "#111827"},
                                ),
                                html.P(
                                    "Les filtres en haut de page permettent d’ajuster la période, le genre, la plateforme et le périmètre éditeur. "
                                    "Les indicateurs clés synthétisent le volume de ventes, le nombre de jeux, le genre et la plateforme dominants, "
                                    "ainsi que la vente moyenne par jeu et la part de Nintendo. Les onglets suivants détaillent la dynamique par genre "
                                    "et l’analyse par régions et jeux clés.",
                                ),
                                html.H4(
                                    "Contacts",
                                    style={"marginTop": "14px", "marginBottom": "6px", "fontSize": "14px", "color": "#111827"},
                                ),
                                html.Ul(
                                    [
                                        html.Li(
                                            [
                                                html.Span("Portfolio : "),
                                                html.A(
                                                    "walterwhite75.github.io",
                                                    href="https://walterwhite75.github.io",
                                                    target="_blank",
                                                ),
                                            ]
                                        ),
                                        html.Li(
                                            [
                                                html.Span("GitHub : "),
                                                html.A(
                                                    "github.com/WalterWhite75",
                                                    href="https://github.com/WalterWhite75",
                                                    target="_blank",
                                                ),
                                            ]
                                        ),
                                        html.Li(
                                            [
                                                html.Span("Email : "),
                                                html.A(
                                                    "mevlutcakin93@gmail.com",
                                                    href="mailto:mevlut.cakin@example.com",
                                                ),
                                            ]
                                        ),
                                    ],
                                    style={"marginBottom": "0"},
                                ),
                            ],
                        ),
                    ],
                ),
                dcc.Tab(
                    label="Genres & évolution",
                    value="tab-2",
                    style={
                        "padding": "10px 20px",
                        "backgroundColor": "#e5e7eb",
                        "borderTopLeftRadius": "8px",
                        "borderTopRightRadius": "8px",
                        "borderBottom": "1px solid #e5e7eb",
                        "color": "#4b5563",
                        "fontWeight": "500",
                    },
                    selected_style={
                        "padding": "10px 20px",
                        "backgroundColor": "white",
                        "borderTopLeftRadius": "8px",
                        "borderTopRightRadius": "8px",
                        "borderBottom": "1px solid white",
                        "borderTop": "3px solid #2563eb",
                        "color": "#111827",
                        "fontWeight": "600",
                    },
                    children=[
                        # Évolution des ventes globales
                        html.Div(
                            [
                                html.Div(
                                    [
                                        html.Div(
                                            [
                                                html.H3(
                                                    "Évolution des ventes globales",
                                                    style={
                                                        "marginBottom": "0",
                                                        "fontSize": "16px",
                                                        "color": "#111827",
                                                    },
                                                ),
                                                dcc.Checklist(
                                                    id="show-global-series",
                                                    options=[
                                                        {
                                                            "label": "Afficher la courbe globale",
                                                            "value": "global",
                                                        }
                                                    ],
                                                    value=["global"],
                                                    style={"fontSize": "12px"},
                                                ),
                                            ],
                                            style={
                                                "display": "flex",
                                                "justifyContent": "space-between",
                                                "alignItems": "center",
                                                "marginBottom": "8px",
                                            },
                                        ),
                                        dcc.Graph(
                                            id="global-timeseries",
                                            config={"displayModeBar": False, "displaylogo": False},
                                            style={"height": "350px"},
                                        ),
                                    ],
                                    style={
                                        "backgroundColor": "white",
                                        "padding": "10px",
                                        "borderRadius": "10px",
                                        "boxShadow": "0 2px 6px rgba(0,0,0,0.08)",
                                        "marginBottom": "20px",
                                    },
                                ),
                            ],
                        ),
                        # Heatmap + Top genres
                        html.Div(
                            style={"display": "flex", "gap": "20px"},
                            children=[
                                html.Div(
                                    [
                                        html.H3(
                                            "Chaleur des ventes par année et genre",
                                            style={
                                                "marginBottom": "8px",
                                                "fontSize": "16px",
                                                "color": "#111827",
                                            },
                                        ),
                                        dcc.Graph(
                                            id="heatmap-genre-year",
                                            config={"displayModeBar": False, "displaylogo": False},
                                            style={"height": "350px"},
                                        ),
                                    ],
                                    style={
                                        "flex": 1,
                                        "backgroundColor": "white",
                                        "padding": "10px",
                                        "borderRadius": "10px",
                                        "boxShadow": "0 2px 6px rgba(0,0,0,0.08)",
                                    },
                                ),
                                html.Div(
                                    [
                                        html.H3(
                                            "Top genres (ventes globales)",
                                            style={
                                                "marginBottom": "8px",
                                                "fontSize": "16px",
                                                "color": "#111827",
                                            },
                                        ),
                                        dcc.Graph(
                                            id="genre-chart",
                                            config={"displayModeBar": False, "displaylogo": False},
                                            style={"height": "350px"},
                                        ),
                                    ],
                                    style={
                                        "flex": 1,
                                        "backgroundColor": "white",
                                        "padding": "10px",
                                        "borderRadius": "10px",
                                        "boxShadow": "0 2px 6px rgba(0,0,0,0.08)",
                                    },
                                ),
                            ],
                        ),
                    ],
                ),
                dcc.Tab(
                    label="Régions & jeux clés",
                    value="tab-3",
                    style={
                        "padding": "10px 20px",
                        "backgroundColor": "#e5e7eb",
                        "borderTopLeftRadius": "8px",
                        "borderTopRightRadius": "8px",
                        "borderBottom": "1px solid #e5e7eb",
                        "color": "#4b5563",
                        "fontWeight": "500",
                    },
                    selected_style={
                        "padding": "10px 20px",
                        "backgroundColor": "white",
                        "borderTopLeftRadius": "8px",
                        "borderTopRightRadius": "8px",
                        "borderBottom": "1px solid white",
                        "borderTop": "3px solid #2563eb",
                        "color": "#111827",
                        "fontWeight": "600",
                    },
                    children=[
                        # Ventes par région + Top plateformes
                        html.Div(
                            style={"display": "flex", "gap": "20px", "marginTop": "10px", "marginBottom": "20px"},
                            children=[
                                html.Div(
                                    [
                                        html.H3(
                                            "Ventes par région",
                                            style={
                                                "marginBottom": "8px",
                                                "fontSize": "16px",
                                                "color": "#111827",
                                            },
                                        ),
                                        dcc.Graph(
                                            id="region-chart",
                                            config={"displayModeBar": False, "displaylogo": False},
                                            style={"height": "350px"},
                                        ),
                                    ],
                                    style={
                                        "flex": 1,
                                        "backgroundColor": "white",
                                        "padding": "10px",
                                        "borderRadius": "10px",
                                        "boxShadow": "0 2px 6px rgba(0,0,0,0.08)",
                                    },
                                ),
                                html.Div(
                                    [
                                        html.H3(
                                            "Top plateformes",
                                            style={
                                                "marginBottom": "8px",
                                                "fontSize": "16px",
                                                "color": "#111827",
                                            },
                                        ),
                                        dcc.Graph(
                                            id="platform-chart",
                                            config={"displayModeBar": False, "displaylogo": False},
                                            style={"height": "350px"},
                                        ),
                                    ],
                                    style={
                                        "flex": 1,
                                        "backgroundColor": "white",
                                        "padding": "10px",
                                        "borderRadius": "10px",
                                        "boxShadow": "0 2px 6px rgba(0,0,0,0.08)",
                                    },
                                ),
                            ],
                        ),
                        # Top 10 jeux (plein largeur)
                        html.Div(
                            [
                                html.H3(
                                    "Top 10 jeux par ventes globales",
                                    style={
                                        "marginBottom": "8px",
                                        "fontSize": "16px",
                                        "color": "#111827",
                                    },
                                ),
                                dash_table.DataTable(
                                    id="top-games-table",
                                    columns=[
                                        {"name": "Jeu", "id": "Name"},
                                        {"name": "Plateforme", "id": "Platform"},
                                        {"name": "Année", "id": "Year"},
                                        {"name": "Genre", "id": "Genre"},
                                        {"name": "Ventes globales (M)", "id": "Global_Sales"},
                                    ],
                                    data=[],
                                    style_table={"height": "350px", "overflowY": "auto"},
                                    style_cell={
                                        "fontFamily": "Arial, sans-serif",
                                        "fontSize": "12px",
                                        "padding": "4px 6px",
                                        "textAlign": "left",
                                    },
                                    style_header={
                                        "fontWeight": "bold",
                                        "backgroundColor": "#f0f0f0",
                                    },
                                ),
                            ],
                            style={
                                "backgroundColor": "white",
                                "padding": "10px",
                                "borderRadius": "10px",
                                "boxShadow": "0 2px 6px rgba(0,0,0,0.08)",
                            },
                        ),
                    ],
                ),
            ],
        ),

        # ==========================
        #  INSIGHTS (communs)
        # ==========================
        html.Div(
            id="insights-block",
            style={
                "marginTop": "20px",
                "backgroundColor": "white",
                "padding": "14px 18px",
                "borderRadius": "10px",
                "boxShadow": "0 2px 6px rgba(0,0,0,0.08)",
                "lineHeight": "1.5",
                "borderTop": "3px solid #e5e7eb",
            },
        ),
    ],
)


# ===============================
# 3. CALLBACKS
# ===============================
@app.callback(
    [
        Output("kpi-row", "children"),
        Output("region-chart", "figure"),
        Output("genre-chart", "figure"),
        Output("global-timeseries", "figure"),
        Output("platform-chart", "figure"),
        Output("heatmap-genre-year", "figure"),
        Output("top-games-table", "data"),
        Output("insights-block", "children"),
        Output("platform-filter", "disabled"),
        Output("platform-filter", "style"),
    ],
    [
        Input("year-filter", "value"),
        Input("genre-filter", "value"),
        Input("platform-filter", "value"),
        Input("publisher-scope", "value"),
        Input("tabs", "value"),
        Input("metric-select", "value"),
        Input("show-global-series", "value"),
    ],
)
def update_dashboard(year_range, selected_genres, selected_platforms, publisher_scope, active_tab, metric, show_global_series):
    # Désactiver / griser le filtre plateforme sur l'onglet "Genres & évolution"
    platform_disabled = active_tab == "tab-2"

    # Style dynamique du dropdown plateforme : gris plus foncé lorsqu'il est désactivé
    if platform_disabled:
        platform_style = {
            "backgroundColor": "#d1d5db",  # gris moyen
            "color": "#374151",            # texte gris foncé
        }
    else:
        platform_style = {
            "backgroundColor": "white",
            "color": "#111827",
        }

    # Quand on est sur l'onglet Genres & évolution, on ignore le filtre plateforme
    effective_platforms = None if active_tab == "tab-2" else selected_platforms

    dff = df[(df["Year"] >= year_range[0]) & (df["Year"] <= year_range[1])]

    # Normalisation de la métrique utilisée pour certains graphiques
    # On se base sur les colonnes du dataframe global pour éviter toute référence à dff avant sa définition
    if metric is None or metric not in df.columns:
        metric = "Global_Sales"

    metric_labels = {
        "Global_Sales": "Ventes globales (millions)",
        "NA_Sales": "Ventes Amérique du Nord (millions)",
        "EU_Sales": "Ventes Europe (millions)",
        "JP_Sales": "Ventes Japon (millions)",
        "Other_Sales": "Ventes autres régions (millions)",
    }
    metric_label = metric_labels.get(metric, "Ventes (millions)")

    if selected_genres:
        dff = dff[dff["Genre"].isin(selected_genres)]

    if effective_platforms:
        dff = dff[dff["Platform"].isin(effective_platforms)]

    # Filtre éditeur (Nintendo vs marché)
    if "Publisher" in dff.columns:
        if publisher_scope == "nintendo":
            dff = dff[dff["Publisher"].str.contains("Nintendo", case=False, na=False)]
        elif publisher_scope == "non_nintendo":
            dff = dff[~dff["Publisher"].str.contains("Nintendo", case=False, na=False)]
        # if "all" -> pas de filtre supplémentaire

    # ================= KPIs =================
    # KPI supplémentaires : vente moyenne par jeu et part Nintendo
    if dff.empty:
        total_sales = 0
        n_games = 0
        top_genre = "–"
        top_platform = "–"
        avg_sales = 0
        nintendo_share_label = "N/A"
    else:
        total_sales = dff["Global_Sales"].sum()
        n_games = len(dff)
        top_genre = (
            dff.groupby("Genre")["Global_Sales"].sum().sort_values(ascending=False).index[0]
        )
        top_platform = (
            dff.groupby("Platform")["Global_Sales"].sum().sort_values(ascending=False).index[0]
        )
        avg_sales = (total_sales / n_games) if n_games else 0
        if publisher_scope == "all" and "Publisher" in dff.columns and total_sales > 0:
            nintendo_sales = dff[dff["Publisher"].str.contains("Nintendo", case=False, na=False)]["Global_Sales"].sum()
            nintendo_share = (nintendo_sales / total_sales) * 100 if total_sales > 0 else 0
            nintendo_share_label = f"{nintendo_share:.1f} %"
        else:
            nintendo_share_label = "N/A"

    kpis = [
        kpi_block("Ventes globales", f"{format_millions(total_sales, 1)} M"),
        kpi_block("Nombre de jeux", f"{format_millions(n_games, 0)}"),
        kpi_block("Genre dominant", top_genre),
        kpi_block("Plateforme dominante", top_platform),
        kpi_block("Vente moyenne / jeu", f"{format_millions(avg_sales, 2)} M"),
        kpi_block("Part Nintendo (ventes)", nintendo_share_label),
    ]

    # ================= GRAPHIQUES =================
    if dff.empty:
        empty_fig = px.scatter(title="Aucune donnée avec les filtres actuels")
        if active_tab == "tab-1":
            insights_children = html.Div()
        else:
            insights_children = html.Div(
                [
                    html.H3(
                        "Insights clés",
                        style={"marginBottom": "6px", "fontSize": "16px", "color": "#111827"},
                    ),
                    html.P("Aucune donnée n'est disponible pour les filtres sélectionnés."),
                ]
            )
        return kpis, empty_fig, empty_fig, empty_fig, empty_fig, empty_fig, [], insights_children, platform_disabled, platform_style

    # Ventes régionales (camembert)
    region_df = pd.DataFrame(
        {
            "Région": ["Amérique du Nord", "Europe", "Japon", "Autres"],
            "Ventes": [
                dff["NA_Sales"].sum(),
                dff["EU_Sales"].sum(),
                dff["JP_Sales"].sum(),
                dff["Other_Sales"].sum(),
            ],
        }
    )

    fig_region = px.pie(
        region_df,
        names="Région",
        values="Ventes",
        hole=0.4,
    )

    fig_region.update_traces(
        textposition="inside",
        textinfo="percent+label",
        hovertemplate="Région : %{label}<br>Ventes : %{value:.1f} M<extra></extra>",
        marker=dict(line=dict(color="#ffffff", width=1.2)),
    )

    fig_region.update_layout(
        template="simple_white",
        height=350,
        margin=dict(l=40, r=20, t=40, b=40),
        showlegend=False,
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Arial, sans-serif", size=11, color="#111827"),
    )

    # Top genres (utilise la métrique sélectionnée)
    genre_df = (
        dff.groupby("Genre")[metric]
        .sum()
        .sort_values(ascending=False)
        .head(10)
        .reset_index()
    )
    # Libellés formatés avec espace au millier
    genre_df["label"] = genre_df[metric].apply(lambda v: format_millions(v, 1))
    fig_genre = px.bar(
        genre_df,
        x=metric,
        y="Genre",
        orientation="h",
        text="label",
    )
    genre_colors = ["#3b82f6"] * len(genre_df)
    if not genre_df.empty:
        genre_colors[0] = "#1d4ed8"

    fig_genre.update_traces(
        marker_color=genre_colors,
        marker_line_color="#1d4ed8",
        marker_line_width=1.4,
        textposition="outside",
        textfont=dict(size=11),
        hovertemplate="Genre : %{y}<br>" + metric_label + " : %{x:.1f}<extra></extra>",
    )
    fig_genre.update_layout(
        template="simple_white",
        height=350,
        margin=dict(l=90, r=30, t=40, b=40),
        xaxis_title=metric_label,
        yaxis_title="Genre",
        yaxis=dict(categoryorder="total ascending"),
        bargap=0.25,
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Arial, sans-serif", size=11, color="#111827"),
        showlegend=False,
    )
    fig_genre.update_xaxes(fixedrange=True, showgrid=True, gridcolor="#e5e7eb", zeroline=False)
    fig_genre.update_yaxes(fixedrange=True, showgrid=False)

    # Time series (multi-courbes : globale + par genre ou par plateforme)
    # ts_df reste basé sur dff pour les insights (meilleure année, etc.)
    ts_df = dff.groupby("Year")[metric].sum().reset_index()

    # Base pour la courbe globale : on repart du dataframe filtré par année + périmètre éditeur,
    # indépendamment des filtres de genre / plateforme pour garder une vraie vision globale.
    ts_base = df[(df["Year"] >= year_range[0]) & (df["Year"] <= year_range[1])].copy()
    if "Publisher" in ts_base.columns:
        if publisher_scope == "nintendo":
            ts_base = ts_base[ts_base["Publisher"].str.contains("Nintendo", case=False, na=False)]
        elif publisher_scope == "non_nintendo":
            ts_base = ts_base[~ts_base["Publisher"].str.contains("Nintendo", case=False, na=False)]

    # Courbe globale
    ts_global = ts_base.groupby("Year")[metric].sum().reset_index()
    ts_global["Série"] = "Global"

    curves = []

    # Gestion du bouton "Afficher la courbe globale"
    include_global = True
    if show_global_series is not None and "global" not in show_global_series:
        include_global = False

    if include_global:
        curves.append(ts_global)

    # Si l'utilisateur filtre par genre, on ajoute une courbe par genre sélectionné
    if selected_genres:
        ts_gen = (
            ts_base[ts_base["Genre"].isin(selected_genres)]
            .groupby(["Year", "Genre"])[metric]
            .sum()
            .reset_index()
        )
        ts_gen = ts_gen.rename(columns={"Genre": "Série"})
        curves.append(ts_gen)
    # Sinon, si aucun genre sélectionné mais des plateformes filtrées, on trace par plateforme
    elif effective_platforms:
        ts_plat = (
            ts_base[ts_base["Platform"].isin(effective_platforms)]
            .groupby(["Year", "Platform"])[metric]
            .sum()
            .reset_index()
        )
        ts_plat = ts_plat.rename(columns={"Platform": "Série"})
        curves.append(ts_plat)

    # Si aucune courbe n'a été ajoutée (global décoché et aucun filtre genre/plateforme),
    # on n'affiche pas la courbe globale par défaut : on affiche un graphique "vide" explicite.
    if curves:
        ts_all = pd.concat(curves, ignore_index=True)
        fig_ts = px.line(
            ts_all,
            x="Year",
            y=metric,
            color="Série",
            markers=True,
        )
        fig_ts.update_traces(line=dict(width=2.3), marker=dict(size=5))
    else:
        fig_ts = px.scatter(title="Aucune série sélectionnée")

    fig_ts.update_layout(
        height=350,
        margin=dict(l=40, r=20, t=40, b=40),
        xaxis_title="Année",
        yaxis_title=metric_label,
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Arial, sans-serif", size=11, color="#111827"),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            title=None,
        ),
    )
    fig_ts.update_xaxes(fixedrange=True, showgrid=True, gridcolor="#e5e7eb", zeroline=False)
    fig_ts.update_yaxes(fixedrange=True, showgrid=True, gridcolor="#e5e7eb", zeroline=False)

    # Top plateformes (utilise la métrique sélectionnée)
    plat_df = (
        dff.groupby("Platform")[metric]
        .sum()
        .sort_values(ascending=False)
        .head(10)
        .reset_index()
    )
    # Libellés formatés avec espace au millier
    plat_df["label"] = plat_df[metric].apply(lambda v: format_millions(v, 1))
    fig_plat = px.bar(
        plat_df,
        x=metric,
        y="Platform",
        orientation="h",
        text="label",
    )
    plat_colors = ["#3b82f6"] * len(plat_df)
    if not plat_df.empty:
        plat_colors[0] = "#1d4ed8"

    fig_plat.update_traces(
        marker_color=plat_colors,
        marker_line_color="#1d4ed8",
        marker_line_width=1.4,
        textposition="outside",
        textfont=dict(size=11),
        hovertemplate="Plateforme : %{y}<br>" + metric_label + " : %{x:.1f}<extra></extra>",
    )
    fig_plat.update_layout(
        template="simple_white",
        height=350,
        margin=dict(l=90, r=30, t=40, b=40),
        xaxis_title=metric_label,
        yaxis_title="Plateforme",
        yaxis=dict(categoryorder="total ascending"),
        bargap=0.25,
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Arial, sans-serif", size=11, color="#111827"),
        showlegend=False,
    )
    fig_plat.update_xaxes(fixedrange=True, showgrid=True, gridcolor="#e5e7eb", zeroline=False)
    fig_plat.update_yaxes(fixedrange=True, showgrid=False)

    # Heatmap année x genre (part des ventes par genre et par année)
    heat_df = (
        dff.groupby(["Year", "Genre"])["Global_Sales"]
        .sum()
        .reset_index()
    )
    # Part des ventes (%) du genre dans l'année
    heat_df["Total_Year"] = heat_df.groupby("Year")["Global_Sales"].transform("sum")
    heat_df["Share"] = (heat_df["Global_Sales"] / heat_df["Total_Year"]) * 100

    fig_heat = px.density_heatmap(
        heat_df,
        x="Year",
        y="Genre",
        z="Share",
        color_continuous_scale="RdPu",
    )
    fig_heat.update_layout(
        height=350,
        margin=dict(l=80, r=20, t=40, b=40),
        xaxis_title="Année",
        yaxis_title="Genre",
        coloraxis_colorbar=dict(
            title="Part des ventes (%)",
        ),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Arial, sans-serif", size=11, color="#111827"),
    )
    fig_heat.update_xaxes(
        fixedrange=True,
        showgrid=False,
        tickmode="linear",
        dtick=5,
    )
    fig_heat.update_yaxes(
        fixedrange=True,
        showgrid=False,
    )

    # Top 10 jeux par ventes globales (on ignore les lignes sans ventes)
    top_games = (
        dff.dropna(subset=["Global_Sales"])
        .sort_values("Global_Sales", ascending=False)[
            ["Name", "Platform", "Year", "Genre", "Global_Sales"]
        ]
        .head(10)
    )
    table_data = top_games.to_dict("records")

    # Bloc d'insights automatiques, adapté à l'onglet
    # Région la plus contributrice
    region_totals = {
        "Amérique du Nord": dff["NA_Sales"].sum(),
        "Europe": dff["EU_Sales"].sum(),
        "Japon": dff["JP_Sales"].sum(),
        "Autres": dff["Other_Sales"].sum(),
    }
    best_region = max(region_totals, key=region_totals.get)
    best_region_value = region_totals[best_region]

    # Ventes du top genre (en Global_Sales pour la vision globale)
    genre_totals = (
        dff.groupby("Genre")["Global_Sales"]
        .sum()
        .sort_values(ascending=False)
        .reset_index()
    )
    top_genre_sales = genre_totals.iloc[0]["Global_Sales"] if not genre_totals.empty else 0

    # Meilleure année (basée sur la métrique sélectionnée)
    if not ts_df.empty:
        best_year_row = ts_df.loc[ts_df[metric].idxmax()]
        best_year = int(best_year_row["Year"])
        best_year_sales = best_year_row[metric]
    else:
        best_year = None
        best_year_sales = 0

    # Jeu le plus vendu (pour l'onglet 3)
    if not table_data:
        top_game_name = None
        top_game_platform = None
        top_game_sales = 0
    else:
        top_game = table_data[0]
        top_game_name = top_game["Name"]
        top_game_platform = top_game["Platform"]
        top_game_sales = top_game["Global_Sales"]

    # Construction des insights selon l'onglet actif
    if active_tab == "tab-1":
        # Pas d'insights sur l'onglet d'introduction
        insights_children = html.Div()
    elif active_tab == "tab-2":
        # Onglet Genres & évolution
        lines = [
            html.Li(
                f"Sur la période sélectionnée, les ventes atteignent {total_sales:.1f} M, "
                + (
                    f"avec un pic en {best_year} (≈ {best_year_sales:.1f} M)."
                    if best_year is not None
                    else ""
                )
            ),
            html.Li(
                f"Le genre le plus porteur est {top_genre} (≈ {top_genre_sales:.1f} M), "
                "ce que l'on retrouve dans le Top genres et la répartition par année."
            ),
            html.Li(
                "La heatmap met en évidence la concentration des ventes sur quelques genres clés, "
                "ce qui aide à identifier les thématiques les plus porteuses pour un futur jeu."
            ),
        ]
        insights_children = html.Div(
            [
                html.H3(
                    "Insights clés – Genres & évolution",
                    style={"marginBottom": "6px", "fontSize": "16px", "color": "#111827"},
                ),
                html.Ul(lines, style={"marginBottom": "0"}),
            ]
        )
    elif active_tab == "tab-3":
        # Onglet Régions & jeux clés
        lines = [
            html.Li(
                f"Le périmètre sélectionné représente {total_sales:.1f} M de ventes pour {n_games} jeux, "
                f"soit {avg_sales:.2f} M en moyenne par jeu."
            ),
            html.Li(
                f"La région la plus contributrice est {best_region} (≈ {best_region_value:.1f} M de ventes)."
            ),
            html.Li(
                (
                    f"Le jeu le plus vendu est \"{top_game_name}\" sur {top_game_platform} "
                    f"(≈ {top_game_sales:.1f} M), "
                    + (
                        f"avec une part de Nintendo d'environ {nintendo_share_label} sur ce segment."
                        if nintendo_share_label != "N/A"
                        else "ce qui illustre les titres phares du marché."
                    )
                )
                if top_game_name is not None
                else "Les jeux les plus vendus permettent d'identifier des licences et plateformes à fort potentiel."
            ),
        ]
        insights_children = html.Div(
            [
                html.H3(
                    "Insights clés – Régions & jeux",
                    style={"marginBottom": "6px", "fontSize": "16px", "color": "#111827"},
                ),
                html.Ul(lines, style={"marginBottom": "0"}),
            ]
        )
    elif active_tab == "tab-4":
        # Onglet Recommandations
        # Recommandations intégrant l’idée des jeux en monde ouvert tendance 2010–2020
        # On privilégie la lecture des régions sur la période récente (2010–2020) pour adapter la stratégie aux tendances actuelles
        recent_dff = dff[(dff["Year"] >= 2010) & (dff["Year"] <= 2020)]
        if recent_dff.empty:
            # Si aucune donnée récente, on reste sur le périmètre actuel
            recent_region_totals = region_totals
        else:
            recent_region_totals = {
                "Amérique du Nord": recent_dff["NA_Sales"].sum(),
                "Europe": recent_dff["EU_Sales"].sum(),
                "Japon": recent_dff["JP_Sales"].sum(),
                "Autres": recent_dff["Other_Sales"].sum(),
            }
        best_recent_region = max(recent_region_totals, key=recent_region_totals.get)
        best_recent_region_value = recent_region_totals[best_recent_region]

        reco_lines = [
            html.Li(
                f"Orienter le prochain projet vers un titre {top_genre.lower()} en monde ouvert, "
                "avec une carte vaste, des quêtes principales et secondaires, des systèmes de progression et d'exploration proches des grands standards de la décennie 2010."
            ),
            html.Li(
                "Concevoir un univers riche, structuré en zones et missions, avec des environnements inspirés de situations ou lieux crédibles, "
                "afin de toucher une clientèle plus large tout en conservant la patte Nintendo (gameplay accessible, direction artistique forte)."
            ),
            html.Li(
                f"Ancrer ce futur titre en priorité sur les plateformes Nintendo les plus performantes de la période récente et cibler en priorité la région {best_recent_region} "
                f"(≈ {best_recent_region_value:.1f} M de ventes entre 2010 et 2020), tout en adaptant le positionnement pour l'Europe et le Japon."
            ),
            html.Li(
                "Renforcer la durée de vie du jeu via du contenu additionnel (mises à jour, nouvelles zones, événements in‑game) plutôt que par une simple multiplication des plateformes."
            ),
            html.Li(
                "En parallèle, envisager une seconde stratégie basée sur une franchise récurrente à sortie quasi annuelle, "
                "avec des itérations régulières qui capitalisent sur la notoriété de la licence (à l'image des jeux de sport ou de certaines séries historiques), "
                "afin de sécuriser un revenu plus prévisible à court terme."
            ),
        ]
        insights_children = html.Div(
            [
                html.H3(
                    "Insights clés – Recommandations",
                    style={"marginBottom": "6px", "fontSize": "16px", "color": "#111827"},
                ),
                html.Ul(reco_lines, style={"marginBottom": "0"}),
            ]
        )
    else:
        # Fallback générique
        lines = [
            html.Li(
                f"Le périmètre sélectionné représente {total_sales:.1f} M de ventes pour {n_games} jeux, "
                f"soit {avg_sales:.2f} M en moyenne par jeu."
            ),
            html.Li(
                f"Le genre le plus porteur est {top_genre} (≈ {top_genre_sales:.1f} M) "
                f"et la plateforme dominante est {top_platform}."
            ),
            html.Li(
                f"La région la plus contributrice est {best_region} (≈ {best_region_value:.1f} M de ventes)."
            ),
        ]
        insights_children = html.Div(
            [
                html.H3(
                    "Insights clés",
                    style={"marginBottom": "6px", "fontSize": "16px", "color": "#111827"},
                ),
                html.Ul(lines, style={"marginBottom": "0"}),
            ]
        )

    return kpis, fig_region, fig_genre, fig_ts, fig_plat, fig_heat, table_data, insights_children, platform_disabled, platform_style


if __name__ == "__main__":
    app.run(debug=True)