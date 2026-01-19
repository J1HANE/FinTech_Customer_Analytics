# ======================================================
# DASHBOARD LUXUEUX — Dark Mode, KPI stylés, Grid Layout
# ======================================================

import pandas as pd
import dash
from dash import dcc, html
from dash.dependencies import Input, Output
import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio

# ----------------------------
# 1️⃣ CHARGER LES DONNÉES
# ----------------------------
df = pd.read_csv("data/transactions_clean.csv")
clients = pd.read_csv("data/clients_segmentes.csv")
df['transaction_date'] = pd.to_datetime(df['transaction_date'])
df['month'] = df['transaction_date'].dt.to_period('M').astype(str)
df = df.merge(clients[['client_id','segment']], on='client_id', how='left')

# ----------------------------
# 2️⃣ STYLE PLOTLY DARK
# ----------------------------
pio.templates.default = "plotly_dark"

# ----------------------------
# 3️⃣ INIT DASH APP
# ----------------------------
app = dash.Dash(__name__)
app.title = "Dashboard Transactions"

# ----------------------------
# 4️⃣ LAYOUT
# ----------------------------
app.layout = html.Div(style={'backgroundColor':'#0e0e0e','color':'white','padding':'20px','fontFamily':'Arial'}, children=[

    html.H1("Dashboard Transactions", style={'textAlign':'center','marginBottom':'30px'}),

    # GRID KPI
    html.Div(id='kpi-cards', style={'display':'grid','gridTemplateColumns':'repeat(4, 1fr)','gap':'20px','marginBottom':'40px'}),

    # Filters
    html.Div([
        html.Div([
            html.Label("Filtrer par mois:"),
            dcc.Dropdown(
                id='filter-month',
                options=[{'label': m, 'value': m} for m in sorted(df['month'].unique())],
                multi=True,
                placeholder="Sélectionner un mois",
                style={'color':'black'}
            ),
        ], style={'marginBottom':'15px'}),
        html.Div([
            html.Label("Filtrer par segment:"),
            dcc.Dropdown(
                id='filter-segment',
                options=[{'label': s, 'value': s} for s in sorted(df['segment'].dropna().unique())],
                multi=True,
                placeholder="Sélectionner un segment",
                style={'color':'black'}
            ),
        ], style={'marginBottom':'15px'}),
        html.Div([
            html.Label("Filtrer par catégorie:"),
            dcc.Dropdown(
                id='filter-category',
                options=[{'label': c, 'value': c} for c in sorted(df['category'].unique())],
                multi=True,
                placeholder="Sélectionner une catégorie",
                style={'color':'black'}
            ),
        ], style={'marginBottom':'15px'}),
        html.Div([
            html.Label("Filtrer par canal:"),
            dcc.Dropdown(
                id='filter-channel',
                options=[{'label': c, 'value': c} for c in sorted(df['channel'].unique())],
                multi=True,
                placeholder="Sélectionner un canal",
                style={'color':'black'}
            ),
        ])
    ], style={'width':'50%','margin':'auto','marginBottom':'40px'}),

    # Graphiques grid
    html.Div([
        dcc.Graph(id='graph-category-spent', style={'marginBottom':'30px'}),
        dcc.Graph(id='graph-monthly-trends', style={'marginBottom':'30px'}),
        dcc.Graph(id='graph-channel-pie', style={'marginBottom':'30px'}),
        dcc.Graph(id='graph-segment-scatter', style={'marginBottom':'30px'}),
        dcc.Graph(id='graph-top-clients', style={'marginBottom':'30px'}),
    ])
])

# ----------------------------
# 5️⃣ CALLBACK
# ----------------------------
@app.callback(
    [
        Output('kpi-cards','children'),
        Output('graph-category-spent','figure'),
        Output('graph-monthly-trends','figure'),
        Output('graph-channel-pie','figure'),
        Output('graph-segment-scatter','figure'),
        Output('graph-top-clients','figure')
    ],
    [
        Input('filter-month','value'),
        Input('filter-segment','value'),
        Input('filter-category','value'),
        Input('filter-channel','value')
    ]
)
def update_dashboard(months, segments, categories, channels):
    dff = df.copy()
    if months: dff = dff[dff['month'].isin(months)]
    if segments: dff = dff[dff['segment'].isin(segments)]
    if categories: dff = dff[dff['category'].isin(categories)]
    if channels: dff = dff[dff['channel'].isin(channels)]

    # KPI
    total_revenue = dff['transaction_amount'].sum()
    total_clients = dff['client_id'].nunique()
    total_transactions = len(dff)
    avg_spent = dff.groupby('client_id')['transaction_amount'].sum().mean()

    max_revenue = df['transaction_amount'].sum()
    max_transactions = len(df)
    max_clients = df['client_id'].nunique()
    max_avg = df.groupby('client_id')['transaction_amount'].sum().mean()

    # Création des cartes KPI
    kpi_cards = [
        html.Div([
            html.H4("Total Revenue", style={'marginBottom':'5px'}),
            html.H2(f"{total_revenue:,.2f}"),
            html.Div(style={'height':'10px','backgroundColor':'#333','borderRadius':'5px','marginTop':'5px'}, children=[
                html.Div(style={'width':f"{total_revenue/max_revenue*100:.1f}%", 'height':'100%', 'backgroundColor':'#00ccff', 'borderRadius':'5px'})
            ])
        ], style={'padding':'20px','backgroundColor':'#1f1f1f','borderRadius':'10px','textAlign':'center'}),
        
        html.Div([
            html.H4("Total Clients", style={'marginBottom':'5px'}),
            html.H2(f"{total_clients}"),
            html.Div(style={'height':'10px','backgroundColor':'#333','borderRadius':'5px','marginTop':'5px'}, children=[
                html.Div(style={'width':f"{total_clients/max_clients*100:.1f}%", 'height':'100%', 'backgroundColor':'#ff9900', 'borderRadius':'5px'})
            ])
        ], style={'padding':'20px','backgroundColor':'#1f1f1f','borderRadius':'10px','textAlign':'center'}),

        html.Div([
            html.H4("Total Transactions", style={'marginBottom':'5px'}),
            html.H2(f"{total_transactions}"),
            html.Div(style={'height':'10px','backgroundColor':'#333','borderRadius':'5px','marginTop':'5px'}, children=[
                html.Div(style={'width':f"{total_transactions/max_transactions*100:.1f}%", 'height':'100%', 'backgroundColor':'#33cc33', 'borderRadius':'5px'})
            ])
        ], style={'padding':'20px','backgroundColor':'#1f1f1f','borderRadius':'10px','textAlign':'center'}),

        html.Div([
            html.H4("Avg Spent per Client", style={'marginBottom':'5px'}),
            html.H2(f"{avg_spent:,.2f}"),
            html.Div(style={'height':'10px','backgroundColor':'#333','borderRadius':'5px','marginTop':'5px'}, children=[
                html.Div(style={'width':f"{avg_spent/max_avg*100:.1f}%", 'height':'100%', 'backgroundColor':'#ff3399', 'borderRadius':'5px'})
            ])
        ], style={'padding':'20px','backgroundColor':'#1f1f1f','borderRadius':'10px','textAlign':'center'})
    ]

    # Graphiques
    fig_category = px.bar(
        dff.groupby('category')['transaction_amount'].sum().reset_index(),
        x='category', y='transaction_amount',
        title="Dépenses par catégorie", color='transaction_amount', color_continuous_scale='Teal'
    )
    fig_monthly = px.line(
        dff.groupby('month')['transaction_amount'].sum().reset_index(),
        x='month', y='transaction_amount',
        title="Évolution mensuelle des dépenses", markers=True
    )
    fig_channel = px.pie(
        dff, names='channel', values='transaction_amount',
        title="Répartition des transactions par canal"
    )
    client_summary = dff.groupby('client_id').agg(
        total_spent=('transaction_amount','sum'),
        frequency=('transaction_amount','count')
    ).reset_index().merge(clients[['client_id','segment']], on='client_id', how='left')
    fig_scatter = px.scatter(
        client_summary, x='frequency', y='total_spent', color='segment',
        title="Segmentation clients (scatter)", hover_data=['client_id'], color_discrete_sequence=px.colors.qualitative.Set2
    )
    top_clients = dff.groupby('client_id')['transaction_amount'].mean().sort_values(ascending=False).head(10).reset_index()
    fig_top_clients = px.bar(top_clients, x='client_id', y='transaction_amount', title="Top 10 clients par dépense moyenne", color='transaction_amount', color_continuous_scale='Viridis')

    return kpi_cards, fig_category, fig_monthly, fig_channel, fig_scatter, fig_top_clients

# ----------------------------
# 6️⃣ RUN SERVER
# ----------------------------
if __name__ == '__main__':
    app.run(debug=True)
