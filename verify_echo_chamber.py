import sys
import os
sys.path.append(os.path.abspath('.'))

from backend.opinion_dynamics import OpinionSimulation, Opinion
import networkx as nx

# Initialize Simulation
num_nodes = 50
num_communities = 2
p_intra = 0.5  # Increased intra-community probability
p_inter = 0.01 # Low inter-community probability
influence_threshold = 3 # Higher threshold to resist change

print("Initializing simulation...")
sim = OpinionSimulation(num_nodes, num_communities, p_intra, p_inter, influence_threshold)
state = sim.get_state()
print(f"Initialized with {len(state['nodes'])} nodes and {len(state['edges'])} edges.")

# Run Simulation Steps
print("\nRunning simulation steps...")
for i in range(5):
    changes = sim.step()
    print(f"Step {i+1}: {changes} changes")
    
final_state = sim.get_state()

# Verify Clustering
G = sim.graph
avg_clustering = nx.average_clustering(G)
print(f"\nAverage Clustering Coefficient: {avg_clustering}")

# Verify Homophily (Assortativity)
# Map opinions to integers for assortativity calculation
mapping = {Opinion.RED: 0, Opinion.BLUE: 1, Opinion.NEUTRAL: 2}
for n in G.nodes():
    G.nodes[n]['opinion_val'] = mapping[G.nodes[n]['opinion']]
    
assortativity = nx.attribute_assortativity_coefficient(G, 'opinion_val')
print(f"Opinion Assortativity: {assortativity}")

if avg_clustering > 0.1 and assortativity > 0.5:
    print("\nSUCCESS: Graph exhibits high clustering and homophily as expected for Echo Chambers.")
else:
    print("\nWARNING: Graph properties might not be ideal for Echo Chambers. Check parameters.")
