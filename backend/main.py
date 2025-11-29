from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from backend.simulation import Simulation
from backend.opinion_dynamics import OpinionSimulation
import os
from typing import Optional

app = FastAPI()

# Global simulation instance
sim_instance = None

class InitParams(BaseModel):
    mode: str = "awareness" # "awareness" or "echo_chamber"
    num_nodes: int
    # Awareness params
    min_neighbors: Optional[int] = 2
    max_neighbors: Optional[int] = 5
    awareness_threshold: Optional[int] = 0
    adoption_threshold: Optional[int] = 2
    initial_seeds: Optional[int] = 1
    # Echo Chamber params
    num_communities: Optional[int] = 2
    p_intra: Optional[float] = 0.3
    p_inter: Optional[float] = 0.01
    influence_threshold: Optional[int] = 2

@app.post("/api/init")
def init_simulation(params: InitParams):
    global sim_instance
    
    if params.mode == "echo_chamber":
        sim_instance = OpinionSimulation(
            num_nodes=params.num_nodes,
            num_communities=params.num_communities,
            p_intra=params.p_intra,
            p_inter=params.p_inter,
            influence_threshold=params.influence_threshold
        )
    else:
        sim_instance = Simulation(
            num_nodes=params.num_nodes,
            min_neighbors=params.min_neighbors,
            max_neighbors=params.max_neighbors,
            awareness_threshold=params.awareness_threshold,
            adoption_threshold=params.adoption_threshold,
            initial_seeds=params.initial_seeds
        )
    return sim_instance.get_state()

@app.post("/api/step")
def step_simulation():
    global sim_instance
    if not sim_instance:
        raise HTTPException(status_code=400, detail="Simulation not initialized")
    
    changes = sim_instance.step()
    return sim_instance.get_state()

@app.get("/api/state")
def get_state():
    global sim_instance
    if not sim_instance:
        raise HTTPException(status_code=400, detail="Simulation not initialized")
    return sim_instance.get_state()

# Serve frontend static files
# Assuming frontend files are in ../frontend relative to this file
frontend_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")
if os.path.exists(frontend_path):
    app.mount("/", StaticFiles(directory=frontend_path, html=True), name="frontend")
else:
    print(f"Warning: Frontend directory not found at {frontend_path}")
