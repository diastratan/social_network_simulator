import networkx as nx
import random
from enum import Enum
from typing import List, Dict, Any

class Opinion(str, Enum):
    RED = "red"
    BLUE = "blue"
    NEUTRAL = "neutral"

class OpinionSimulation:
    def __init__(self, num_nodes: int, num_communities: int, p_intra: float, p_inter: float, influence_threshold: int):
        self.num_nodes = num_nodes
        self.num_communities = num_communities
        self.p_intra = p_intra
        self.p_inter = p_inter
        self.influence_threshold = influence_threshold
        self.graph = nx.Graph()
        self.step_count = 0
        self._initialize_graph()

    def _initialize_graph(self):
        # Generate Stochastic Block Model graph
        sizes = [self.num_nodes // self.num_communities] * self.num_communities
        # Adjust last community size for remainder
        sizes[-1] += self.num_nodes % self.num_communities
        
        probs = [[self.p_intra if i == j else self.p_inter for j in range(self.num_communities)] for i in range(self.num_communities)]
        
        self.graph = nx.stochastic_block_model(sizes, probs)
        
        # Assign initial opinions based on communities (Homophily)
        # For simplicity, assign different opinions to different communities if possible
        # Or just random opinions but correlated with community
        
        # Let's assign RED to first half of communities, BLUE to second half
        # Community attribute is stored in 'block' by stochastic_block_model
        
        for node in self.graph.nodes():
            community_id = self.graph.nodes[node]['block']
            if community_id < self.num_communities / 2:
                self.graph.nodes[node]['opinion'] = Opinion.RED
            else:
                self.graph.nodes[node]['opinion'] = Opinion.BLUE

    def step(self):
        self.step_count += 1
        changes = []
        
        current_opinions = nx.get_node_attributes(self.graph, 'opinion')
        
        for node in self.graph.nodes():
            my_opinion = current_opinions[node]
            neighbors = list(self.graph.neighbors(node))
            
            if not neighbors:
                continue

            # Count neighbor opinions
            opinion_counts = {op: 0 for op in Opinion}
            for n in neighbors:
                opinion_counts[current_opinions[n]] += 1
            
            # Simple influence rule: if enough neighbors have a different opinion, switch?
            # Or "Echo Chamber" reinforcement: if surrounded by same opinion, become more entrenched (not modeled here yet)
            # Let's implement a simple majority/threshold rule for switching
            
            # If I am RED, can I become BLUE?
            if my_opinion == Opinion.RED:
                if opinion_counts[Opinion.BLUE] >= self.influence_threshold:
                     changes.append((node, Opinion.BLUE))
            elif my_opinion == Opinion.BLUE:
                if opinion_counts[Opinion.RED] >= self.influence_threshold:
                    changes.append((node, Opinion.RED))
            
            # Neutral nodes could adopt majority
            elif my_opinion == Opinion.NEUTRAL:
                 if opinion_counts[Opinion.RED] > opinion_counts[Opinion.BLUE] and opinion_counts[Opinion.RED] >= self.influence_threshold:
                     changes.append((node, Opinion.RED))
                 elif opinion_counts[Opinion.BLUE] > opinion_counts[Opinion.RED] and opinion_counts[Opinion.BLUE] >= self.influence_threshold:
                     changes.append((node, Opinion.BLUE))

        # Apply changes
        for node, new_opinion in changes:
            self.graph.nodes[node]['opinion'] = new_opinion
            
        return len(changes)

    def get_state(self):
        nodes = []
        for n, data in self.graph.nodes(data=True):
            nodes.append({
                "id": n,
                "state": data['opinion'], # Use 'state' key for frontend compatibility, but value is opinion
                "community": data.get('block')
            })
        
        edges = []
        for u, v in self.graph.edges():
            edges.append({"from": u, "to": v})
            
        return {
            "nodes": nodes,
            "edges": edges,
            "step": self.step_count,
            "stats": {
                "red": sum(1 for n in nodes if n['state'] == Opinion.RED),
                "blue": sum(1 for n in nodes if n['state'] == Opinion.BLUE),
                "neutral": sum(1 for n in nodes if n['state'] == Opinion.NEUTRAL)
            }
        }
