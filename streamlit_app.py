import streamlit as st
import pandas as pd
import networkx as nx
import plotly.graph_objects as go

st.set_page_config(page_title="Wiring Harness Analyzer", layout="wide")

st.title("⚡ Smart Wiring Harness Analyzer")
st.write("Upload your harness CSV file to detect wiring issues and visualize the network.")

uploaded_file = st.file_uploader("Upload CSV File", type=["csv"])

if uploaded_file:
    df = pd.read_csv(uploaded_file)
    st.subheader("🔍 Raw Data Preview")
    st.dataframe(df)

    # Fault Detection Rules
    df["Issue"] = "OK"
    df.loc[(df["Wire_Length"] > 1000) & (df["Current_Amp"] > 10), "Issue"] = "⚠️ Overheating Risk"
    df.loc[(df["Resistance_Ohm"] > 2.5), "Issue"] = "⚠️ High Resistance"
    df.loc[(df["Voltage_V"] < 5) & (df["Current_Amp"] > 5), "Issue"] = "⚠️ Low Voltage Drop"
    
    st.subheader("🚨 Detected Issues")
    st.dataframe(df[["Wire_ID", "Start_Node", "End_Node", "Issue"]])

    # Network Graph Visualization
    st.subheader("📈 Harness Network Graph")

    G = nx.DiGraph()
    for _, row in df.iterrows():
        G.add_edge(row["Start_Node"], row["End_Node"], weight=row["Wire_Length"], issue=row["Issue"])

    pos = nx.spring_layout(G, seed=42)

    edge_x, edge_y, node_x, node_y = [], [], [], []
    for edge in G.edges():
        x0, y0 = pos[edge[0]]
        x1, y1 = pos[edge[1]]
        edge_x.extend([x0, x1, None])
        edge_y.extend([y0, y1, None])
    for node in G.nodes():
        x, y = pos[node]
        node_x.append(x)
        node_y.append(y)

    edge_trace = go.Scatter(x=edge_x, y=edge_y, line=dict(width=1, color="#888"), hoverinfo='none', mode='lines')
    node_trace = go.Scatter(
        x=node_x, y=node_y, mode='markers+text', text=list(G.nodes()),
        textposition="bottom center", marker=dict(size=15, color="#00CC96", line=dict(width=2))
    )

    fig = go.Figure(data=[edge_trace, node_trace])
    fig.update_layout(showlegend=False, hovermode='closest', margin=dict(b=0,l=0,r=0,t=0))
    st.plotly_chart(fig, use_container_width=True)

    # Optimization Suggestions
    st.subheader("🧠 Optimization Suggestions")
    avg_length = df["Wire_Length"].mean()
    long_wires = df[df["Wire_Length"] > avg_length]
    if not long_wires.empty:
        st.write("🔹 Consider rerouting the following long wires:")
        st.dataframe(long_wires[["Wire_ID", "Wire_Length"]])
    else:
        st.write("✅ No optimization needed — all wires are within optimal length.")
