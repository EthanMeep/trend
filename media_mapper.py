import dash
from dash import dcc, html
from dash.dependencies import Input, Output
import plotly.graph_objects as go
import networkx as nx

# -------------------------
# Theme clusters & media
# -------------------------

  ##Analize media themes is not yet implemented - add your own as these are just an example
theme_clusters = {
    "Psychological": ["Psychological Complexity", "Trauma & Recovery", "Youth in Crisis", "Psychological Horror", "Identity & Duality", "Obsession"],
    "Ethical": ["Moral Ambiguity", "Power & Corruption", "Ethics & Justice", "Rebellion & Revolution"],
    "Narrative": ["Coming-of-Age", "Survival & Incentives", "Found Family", "Queerness & Identity", "Revenge & Retribution", "Friendship & Bonds", "Romance", "Family Dynamics", "Sports Competition"],
}

  ##This list is just an example - add your own
media_theme_map = {
    "Breaking Bad": ["Power & Corruption","Moral Ambiguity","Ethics & Justice","Crime & Underworld","Revenge & Retribution","Obsession","Family Dynamics"],
    "Better Call Saul": ["Ethics & Justice","Power & Corruption","Moral Ambiguity","Legal / Procedural","Psychological Complexity"],
}

# -------------------------
# Build graph
# -------------------------
G = nx.Graph()
for cluster, themes in theme_clusters.items():
    G.add_node(cluster, layer=0)
    for theme in themes:
        G.add_node(theme, layer=1)
        G.add_edge(cluster, theme)
for media, themes in media_theme_map.items():
    G.add_node(media, layer=2)
    for theme in themes:
        if theme in G.nodes:
            G.add_edge(media, theme)
for node in G.nodes:
    G.nodes[node]["connections"] = len(list(G.neighbors(node)))

# -------------------------
# Layout with tighter vertical spacing
# -------------------------
layer_nodes = {0:[],1:[],2:[]}
for node, data in G.nodes(data=True):
    layer_nodes[data["layer"]].append((node,data["connections"]))
for layer in layer_nodes:
    layer_nodes[layer].sort(key=lambda x:-x[1])

x_spacing = 5
cluster_y_spacing = 1.2  # reduced for compact layout
theme_y_spacing = 0.9
media_y_spacing = 0.8

pos = {}
for layer, nodes in layer_nodes.items():
    for i,(node,_) in enumerate(nodes):
        y = -i*(cluster_y_spacing if layer==0 else theme_y_spacing if layer==1 else media_y_spacing)
        pos[node] = (layer*x_spacing, y)

# -------------------------
# Edges
# -------------------------
edge_traces = []
edge_map = {}
for idx,(u,v) in enumerate(G.edges()):
    x0,y0 = pos[u]; x1,y1 = pos[v]
    trace = go.Scatter(x=[x0,x1],y=[y0,y1],mode='lines',
                       line=dict(width=1,color='lightgray'),hoverinfo='none')
    edge_traces.append(trace)
    for n in [u,v]:
        edge_map.setdefault(n,[]).append(idx)

# -------------------------
# Node text (bold, aligned)
# -------------------------
node_traces = []
node_color_map = {0:"blue",1:"green",2:"red"}
node_font_map = {0:12,1:10,2:8}
for node,(x,y) in pos.items():
    layer = G.nodes[node]["layer"]
    trace = go.Scatter(
        x=[x], y=[y], mode='text',
        text=[f"{node} ({G.nodes[node]['connections']})"],
        textposition="middle right",
        textfont=dict(size=node_font_map[layer], color=node_color_map[layer], family="Courier New Bold"),
        hoverinfo='text', name=node
    )
    node_traces.append(trace)

# -------------------------
# Build figure
# -------------------------
app = dash.Dash(__name__)
fig = go.Figure(data=edge_traces + node_traces)
fig.update_layout(title='Interactive Media Map',
                  showlegend=False, hovermode='closest',
                  xaxis=dict(showgrid=False,zeroline=False,showticklabels=False),
                  yaxis=dict(showgrid=False,zeroline=False,showticklabels=False),
                  height=1200,
                  width=1800)

app.layout = html.Div([dcc.Graph(id='network-graph',figure=fig)])

# -------------------------
# Hover callback
# -------------------------
@app.callback(Output('network-graph','figure'),Input('network-graph','hoverData'))
def highlight_edges(hoverData):
    fig_updated = fig
    for i in range(len(G.edges())):
        fig_updated.data[i].line.color='lightgray'
    if hoverData and 'points' in hoverData:
        hovered_idx = hoverData['points'][0]['curveNumber'] - len(G.edges())
        if 0 <= hovered_idx < len(node_traces):
            node_name = list(pos.keys())[hovered_idx]
            for edge_idx in edge_map.get(node_name, []):
                fig_updated.data[edge_idx].line.color='orange'
    return fig_updated

if __name__=="__main__":
    host="127.0.0.1"; port=8050
    print(f"Open: http://{host}:{port}")
    app.run(debug=True,host=host,port=port,use_reloader=False)
