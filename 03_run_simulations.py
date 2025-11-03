#!/usr/bin/env python3
"""Run complete simulation study on real networks"""
import numpy as np
import networkx as nx
import pandas as pd
import pickle
from typing import Dict, List, Tuple
import warnings
warnings.filterwarnings('ignore')

np.random.seed(42)

# Load networks
print("Loading ego-networks...")
with open('./data/ego_networks.pkl', 'rb') as f:
    ego_networks = pickle.load(f)

print(f"Loaded {len(ego_networks)} networks\n")

# Clustering methods
def individual_assignment(G):
    return {node: node for node in G.nodes()}

def random_clustering(G):
    nodes = list(G.nodes())
    n = len(nodes)
    n_clusters = int(np.sqrt(n))
    np.random.shuffle(nodes)
    cluster_size = n // n_clusters
    return {node: min(i // cluster_size, n_clusters - 1) for i, node in enumerate(nodes)}

def modularity_clustering(G):
    import community as community_louvain
    return community_louvain.best_partition(G)

# Metrics
def compute_same_cluster_neighbors(G, clusters):
    s_values = []
    for node in G.nodes():
        node_cluster = clusters[node]
        same_cluster_count = sum(1 for neighbor in G.neighbors(node) 
                                if clusters[neighbor] == node_cluster)
        s_values.append(same_cluster_count)
    return np.mean(s_values), s_values

def compute_modularity_score(G, clusters):
    import community as community_louvain
    return community_louvain.modularity(clusters, G)

# Interference model
class NetworkInterferenceModel:
    def __init__(self, tau=1.0, gamma=0.2, sigma=1.0):
        self.tau = tau
        self.gamma = gamma
        self.sigma = sigma
    
    def generate_outcomes(self, G, treatment):
        n = len(G.nodes())
        A = nx.adjacency_matrix(G, nodelist=sorted(G.nodes())).todense()
        A = np.array(A)
        treatment = np.array(treatment)
        
        outcomes = self.tau * treatment
        spillovers = A @ treatment
        outcomes += self.gamma * spillovers
        outcomes += np.random.normal(0, self.sigma, n)
        return outcomes

# Treatment assignment
def cluster_randomization(G, clusters, p_treat=0.5):
    unique_clusters = list(set(clusters.values()))
    n_treat = int(len(unique_clusters) * p_treat)
    treated_clusters = set(np.random.choice(unique_clusters, n_treat, replace=False))
    
    nodes = sorted(G.nodes())
    treatment = np.zeros(len(nodes))
    for i, node in enumerate(nodes):
        if clusters[node] in treated_clusters:
            treatment[i] = 1
    return treatment

# Estimator
def difference_in_means(outcomes, treatment):
    treated = treatment == 1
    control = treatment == 0
    if np.sum(treated) == 0 or np.sum(control) == 0:
        return np.nan
    return np.mean(outcomes[treated]) - np.mean(outcomes[control])

# Run simulations
print("Running simulations (this takes ~5 minutes)...")
results = []

clustering_methods = ['individual', 'random', 'modularity']
gamma_values = [0.15, 0.20, 0.25]
n_reps = 50

for ego_id, G in ego_networks:
    for method_name in clustering_methods:
        for gamma in gamma_values:
            print(f"Processing: ego={ego_id}, method={method_name}, γ={gamma}")
            
            if method_name == 'individual':
                clusters = individual_assignment(G)
            elif method_name == 'random':
                clusters = random_clustering(G)
            else:
                clusters = modularity_clustering(G)
            
            s_bar, _ = compute_same_cluster_neighbors(G, clusters)
            theoretical_bias = gamma * s_bar
            n_clusters = len(set(clusters.values()))
            modularity = compute_modularity_score(G, clusters)
            
            model = NetworkInterferenceModel(tau=1.0, gamma=gamma, sigma=1.0)
            estimates = []
            
            for rep in range(n_reps):
                treatment = cluster_randomization(G, clusters, p_treat=0.5)
                outcomes = model.generate_outcomes(G, treatment)
                tau_hat = difference_in_means(outcomes, treatment)
                if not np.isnan(tau_hat):
                    estimates.append(tau_hat)
            
            if len(estimates) > 0:
                empirical_bias = np.mean(estimates) - 1.0
                variance = np.var(estimates)
                mse = variance + empirical_bias**2
                
                results.append({
                    'ego_network_id': ego_id,
                    'n_nodes': len(G.nodes()),
                    'n_edges': len(G.edges()),
                    'clustering_method': method_name,
                    'n_clusters': n_clusters,
                    'modularity_score': modularity,
                    'gamma_value': gamma,
                    's_bar': s_bar,
                    'theoretical_bias': theoretical_bias,
                    'empirical_bias': empirical_bias,
                    'variance': variance,
                    'mse': mse
                })

df = pd.DataFrame(results)
df.to_csv('./results/simulation_results.csv', index=False)
print(f"\n✓ Saved results: {len(df)} rows")
