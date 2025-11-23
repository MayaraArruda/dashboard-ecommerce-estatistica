import pandas as pd
import plotly.express as px
import plotly.figure_factory as ff
from dash import Dash, html, dcc, Input, Output

df = pd.read_csv('ecommerce_estatistica.csv')

lista_marcas = df['Marca'].value_counts().head(10).index.tolist()
options = [{'label': marca, 'value': marca} for marca in lista_marcas]

def cria_graficos(marcas_selecionadas):

    # Se o usuário desmarcar tudo, volta ao top 10
    if not marcas_selecionadas:
        marcas_selecionadas = lista_marcas

    filtro_df = df[df['Marca'].isin(marcas_selecionadas)]

    # Proteção: se o filtro ficar vazio, volta ao padrão
    if filtro_df.empty:
        filtro_df = df[df['Marca'].isin(lista_marcas)]

    # Histograma
    fig_hist = px.histogram(filtro_df, x="Nota", nbins=20,
                            title="Distribuição de Notas de Avaliação")

    # Scatter Preço x Nota
    fig_scatter1 = px.scatter(filtro_df, x="Preço", y="Nota",
                              color="Marca", title="Preço x Nota")

    # Scatter Desconto x Qtd_Vendidos
    fig_scatter2 = px.scatter(filtro_df, x="Desconto", y="Qtd_Vendidos",
                              color="Marca", title="Desconto x Qtd_Vendidos")

    # Heatmap — agora seguro pois filtro não fica vazio
    corr = filtro_df[['N_Avaliações', 'Qtd_Vendidos_Cod']].corr()
    z = corr.values
    x = corr.columns.tolist()
    y = corr.columns.tolist()
    fig_heatmap = ff.create_annotated_heatmap(z, x=x, y=y, colorscale="RdBu", showscale=True)
    fig_heatmap.update_layout(title="Correlação - N_Avaliações x Qtd_Vendidos")

    # Barras
    top10 = filtro_df['Marca'].value_counts().head(10)
    fig_bar = px.bar(x=top10.index, y=top10.values, text=top10.values,
                     title="Top 10 Marcas por Frequência")

    # Pizza
    fig_pizza = px.pie(values=top10.values, names=top10.index,
                       title="Participação por Marca (Top 10)", hole=0.3)

    # Densidade
    fig_densidade = px.density_contour(filtro_df, x="Preço", color="Marca",
                                       title="Distribuição de Densidade de Preços")

    # Regressão simples
    fig_reg = px.scatter(filtro_df, x="Desconto", y="Qtd_Vendidos_Cod",
                         title="Regressão de Desconto por Qtd_Vendidos")

    return fig_hist, fig_scatter1, fig_scatter2, fig_heatmap, fig_bar, fig_pizza, fig_densidade, fig_reg


# Dash App

app = Dash(__name__)

app.layout = html.Div([
    html.H1("Dashboard Interativo de Produtos", style={"textAlign": "center"}),

    html.Label("Selecione as marcas:"),
    dcc.Checklist(
        id="id_marcas",
        options=options,
        value=[lista_marcas[0]],
        inline=True
    ),

    html.H2("Distribuições e Comparações"),
    dcc.Graph(id="grafico_hist"),
    dcc.Graph(id="grafico_scatter1"),
    dcc.Graph(id="grafico_scatter2"),
    dcc.Graph(id="grafico_heatmap"),
    dcc.Graph(id="grafico_bar"),
    dcc.Graph(id="grafico_pizza"),
    dcc.Graph(id="grafico_densidade"),
    dcc.Graph(id="grafico_reg"),
])


@app.callback(
    [
        Output("grafico_hist", "figure"),
        Output("grafico_scatter1", "figure"),
        Output("grafico_scatter2", "figure"),
        Output("grafico_heatmap", "figure"),
        Output("grafico_bar", "figure"),
        Output("grafico_pizza", "figure"),
        Output("grafico_densidade", "figure"),
        Output("grafico_reg", "figure"),
    ],
    [Input("id_marcas", "value")]
)
def atualiza_dashboard(marcas_selecionadas):
    return cria_graficos(marcas_selecionadas)


if __name__ == "__main__":
    app.run(debug=True, port=8050)
