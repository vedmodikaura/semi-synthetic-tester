#!/usr/bin/env python3
"""Extract ego-networks from Facebook data"""
import networkx as nx
import gzip
import pickle

print("Loading Facebook combined network...")
G_full = nx.Graph()

with gzip.open('./data/facebook.txt.gz', 'rt') as f:
    for line in f:
        if not line.startswith('#'):
            parts = line.strip().split()
            if len(parts) == 2:
                u, v = int(parts[0]), int(parts[1])
                G_full.add_edge(u, v)

print(f"Loaded: {len(G_full.nodes())} nodes, {len(G_full.edges())} edges")

# Extract top 10 high-degree ego networks
degrees = dict(G_full.degree())
high_degree_nodes = sorted(degrees.items(), key=lambda x: x[1], reverse=True)

ego_networks = []
for ego_node, degree in high_degree_nodes[:10]:
    ego_neighbors = list(G_full.neighbors(ego_node))
    nodes_in_ego_net = [ego_node] + ego_neighbors
    ego_subgraph = G_full.subgraph(nodes_in_ego_net).copy()
    
    if nx.is_connected(ego_subgraph):
        ego_networks.append((ego_node, ego_subgraph))
        print(f"Ego {ego_node}: {len(ego_subgraph.nodes())} nodes, {len(ego_subgraph.edges())} edges")

# Save networks
with open('./data/ego_networks.pkl', 'wb') as f:
    pickle.dump(ego_networks, f)

print(f"\n✓ Saved {len(ego_networks)} networks to ego_networks.pkl")
