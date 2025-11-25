import networkx as nx
import random
from enum import Enum

class NodeState(str, Enum):
    UNAWARE = "unaware"
    AWARE = "aware"
    ADOPTED = "adopted"

class Simulation:
    def __init__(self, num_nodes, min_neighbors, max_neighbors, awareness_threshold, adoption_threshold, initial_seeds):
        self.num_nodes = num_nodes
        self.min_neighbors = min_neighbors
        self.max_neighbors = max_neighbors
        self.awareness_threshold = awareness_threshold
        self.adoption_threshold = adoption_threshold
        self.initial_seeds = initial_seeds
        self.graph = nx.Graph()
        self.step_count = 0
        self._initialize_graph()

    def _initialize_graph(self):
        # Create nodes
        for i in range(self.num_nodes):
            self.graph.add_node(i, state=NodeState.UNAWARE)

        # Create edges (random graph with degree constraints)
        # This is a simple approximation. For strict degree constraints, we might need a different algorithm.
        # Here we iterate and add edges to satisfy min_neighbors, then add some random edges up to max_neighbors.
        
        # Simple approach: Watts-Strogatz or Barabasi-Albert might be better for "social network" feel,
        # but to strictly respect "random number from selected range", we can try to construct it.
        # Let's use a modified random geometric or simply random addition.
        
        # Let's try to ensure connectivity and degree range.
        # For a simple simulation, we can iterate through nodes and add edges.
        
        for i in range(self.num_nodes):
            current_degree = self.graph.degree[i]
            target_degree = random.randint(self.min_neighbors, self.max_neighbors)
            
            if current_degree < target_degree:
                needed = target_degree - current_degree
                potential_neighbors = [n for n in range(self.num_nodes) if n != i and n not in self.graph[i]]
                if potential_neighbors:
                    # Prefer nodes that also need edges?
                    # For simplicity, just pick random available nodes
                    num_to_add = min(needed, len(potential_neighbors))
                    new_neighbors = random.sample(potential_neighbors, num_to_add)
                    self.graph.add_edges_from([(i, n) for n in new_neighbors])

        # Initialize seeds
        seeds = random.sample(range(self.num_nodes), min(self.initial_seeds, self.num_nodes))
        for seed in seeds:
            # Seeds are typically "Adopted" or at least "Aware". 
            # The prompt says: "Seed only 1 node as adopted." 
            # So seeds should be ADOPTED.
            self.graph.nodes[seed]['state'] = NodeState.ADOPTED

    def step(self):
        self.step_count += 1
        changes = []
        
        # We need to compute next state based on current state (synchronous update)
        current_states = nx.get_node_attributes(self.graph, 'state')
        
        for node in self.graph.nodes():
            if current_states[node] == NodeState.ADOPTED:
                continue # Already adopted, no regression in this model

            neighbors = list(self.graph.neighbors(node))
            num_aware_neighbors = sum(1 for n in neighbors if current_states[n] in [NodeState.AWARE, NodeState.ADOPTED])
            num_adopted_neighbors = sum(1 for n in neighbors if current_states[n] == NodeState.ADOPTED)
            
            new_state = current_states[node]
            
            # Awareness Rule
            # "Awareness (knowledge): ... I’ve heard the message"
            # Prompt: "Diffusion rule: Adopt(i)=true if at least 2 neighbors have Adopt=true."
            # Prompt also mentions: "Awareness Threshold" (implied by "number of neigbors needed to be aware")
            
            # Transition: Unaware -> Aware
            if current_states[node] == NodeState.UNAWARE:
                if self.awareness_threshold == 0:
                     # Global broadcast if threshold is 0? 
                     # Or maybe 0 means "instant" but usually 0 threshold implies it happens automatically?
                     # Let's assume 0 means "Global Broadcast" as per plan.
                     # But wait, if it's 0, they should have been aware from start?
                     # Let's handle 0 as "becomes aware if >= 0 neighbors are aware" which is always true?
                     # No, "Global Broadcast" usually means external signal.
                     # Let's stick to neighbor rule: if neighbors_aware >= threshold.
                     # If threshold is 0, maybe we treat it as "Auto-Aware" (Global Signal).
                     pass
                
                if num_aware_neighbors >= self.awareness_threshold:
                     new_state = NodeState.AWARE
                
                # Special case: If awareness threshold is 0, we might want to make everyone aware at step 0 or 1.
                # Let's handle this in the loop: if threshold is 0, everyone becomes aware.
                if self.awareness_threshold == 0:
                    new_state = NodeState.AWARE

            # Transition: Aware -> Adopted (or Unaware -> Adopted if allowed?)
            # Usually you need to be aware to adopt, but the rule "Adopt if neighbors adopted" might skip awareness?
            # "Knowing isn’t the same as adopting" implies the gap.
            # Let's assume you can go Unaware -> Adopted if the adoption pressure is high enough?
            # Or strictly Unaware -> Aware -> Adopted?
            # The prompt says: "Adopt(i)=true if at least 2 neighbors have Adopt=true."
            # It doesn't explicitly say you must be aware first, but "Awareness≠Adoption" suggests distinct states.
            # Let's allow direct transition if adoption condition is met, effectively making them aware and adopted.
            
            if num_adopted_neighbors >= self.adoption_threshold:
                new_state = NodeState.ADOPTED
            
            if new_state != current_states[node]:
                changes.append((node, new_state))
        
        # Apply changes
        for node, state in changes:
            self.graph.nodes[node]['state'] = state
            
        return len(changes)

    def get_state(self):
        nodes = []
        for n, data in self.graph.nodes(data=True):
            nodes.append({
                "id": n,
                "state": data['state'],
                # "label": str(n) # Optional
            })
        
        edges = []
        for u, v in self.graph.edges():
            edges.append({"from": u, "to": v})
            
        return {
            "nodes": nodes,
            "edges": edges,
            "step": self.step_count,
            "stats": {
                "unaware": sum(1 for n in nodes if n['state'] == NodeState.UNAWARE),
                "aware": sum(1 for n in nodes if n['state'] == NodeState.AWARE),
                "adopted": sum(1 for n in nodes if n['state'] == NodeState.ADOPTED)
            }
        }
