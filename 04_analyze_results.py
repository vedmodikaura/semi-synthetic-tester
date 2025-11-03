#!/usr/bin/env python3
"""Analyze simulation results and generate figures"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

sns.set_style("whitegrid")

df = pd.read_csv('./results/simulation_results.csv')

print("="*70)
print("ANALYSIS RESULTS")
print("="*70)

# Validation
theoretical = df['theoretical_bias'].values
empirical = df['empirical_bias'].values
ss_res = np.sum((empirical - theoretical)**2)
ss_tot = np.sum((empirical - np.mean(empirical))**2)
r_squared = 1 - (ss_res / ss_tot)

print(f"\n1. Formula Validation:")
print(f"   R² = {r_squared:.4f}")
print(f"   Correlation = {np.corrcoef(theoretical, empirical)[0,1]:.4f}")

# Figure 1: Validation scatter
fig, ax = plt.subplots(figsize=(8, 8))
methods = df['clustering_method'].values
colors = {'individual': 'green', 'random': 'blue', 'modularity': 'red'}

for method in ['individual', 'random', 'modularity']:
    mask = methods == method
    ax.scatter(theoretical[mask], empirical[mask], 
              alpha=0.6, s=60, label=method.capitalize(),
              color=colors[method])

min_val = min(theoretical.min(), empirical.min())
max_val = max(theoretical.max(), empirical.max())
ax.plot([min_val, max_val], [min_val, max_val], 
       'k--', alpha=0.5, linewidth=2, label='Perfect prediction')

ax.text(0.05, 0.95, f'R² = {r_squared:.4f}', 
       transform=ax.transAxes, fontsize=14, verticalalignment='top',
       bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))

ax.set_xlabel('Theoretical Bias (γs̄)', fontsize=12)
ax.set_ylabel('Empirical Bias', fontsize=12)
ax.set_title('Formula Validation on Real Networks', fontsize=14, fontweight='bold')
ax.legend(loc='lower right')
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('./figures/validation_scatter.png', dpi=300)
print("\n✓ Saved: figures/validation_scatter.png")

# Figure 2: MSE comparison
fig, ax = plt.subplots(figsize=(10, 6))
gamma_values = sorted(df['gamma_value'].unique())

for method in ['individual', 'random', 'modularity']:
    mse_values = []
    for gamma in gamma_values:
        data = df[(df['clustering_method'] == method) & 
                 (df['gamma_value'] == gamma)]
        mse_values.append(data['mse'].mean())
    
    ax.plot(gamma_values, mse_values, 
           label=method.capitalize(), color=colors[method],
           marker='o', linewidth=2.5, markersize=10, alpha=0.8)

ax.set_xlabel('Interference Strength (γ)', fontsize=12)
ax.set_ylabel('Mean Squared Error', fontsize=12)
ax.set_title('MSE Comparison: Bias-Variance Tradeoff', fontsize=13, fontweight='bold')
ax.legend(fontsize=11)
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('./figures/mse_comparison.png', dpi=300)
print("✓ Saved: figures/mse_comparison.png")

# Summary statistics
print("\n2. Bias Summary (γ=0.20, Modularity):")
mod_data = df[(df['clustering_method'] == 'modularity') & 
              (df['gamma_value'] == 0.20)]
summary = mod_data.groupby('ego_network_id').agg({
    'n_nodes': 'first',
    's_bar': 'first',
    'empirical_bias': 'mean',
    'theoretical_bias': 'first'
}).round(2)
print(summary)

# Extreme cases
extreme = summary[summary['s_bar'] > 40].sort_values('empirical_bias', ascending=False)
if len(extreme) > 0:
    print("\n3. Catastrophic Bias Cases (s̄ > 40):")
    for idx, row in extreme.head(3).iterrows():
        overestimate_pct = (row['empirical_bias'] / 1.0) * 100
        print(f"   Ego {idx}: bias={row['empirical_bias']:.1f} ({overestimate_pct:.0f}% overestimation)")

print("\n" + "="*70)
print("REPLICATION COMPLETE")
print("="*70)
