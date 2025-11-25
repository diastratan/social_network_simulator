// DOM Elements
const numNodesInput = document.getElementById('num-nodes');
const minNeighborsInput = document.getElementById('min-neighbors');
const maxNeighborsInput = document.getElementById('max-neighbors');
const initialSeedsInput = document.getElementById('initial-seeds');
const awarenessThresholdInput = document.getElementById('awareness-threshold');
const adoptionThresholdInput = document.getElementById('adoption-threshold');

const valNumNodes = document.getElementById('val-num-nodes');
const valInitialSeeds = document.getElementById('val-initial-seeds');
const valAwarenessThreshold = document.getElementById('val-awareness-threshold');
const valAdoptionThreshold = document.getElementById('val-adoption-threshold');

const btnInit = document.getElementById('btn-init');
const btnStep = document.getElementById('btn-step');
const btnPlay = document.getElementById('btn-play');

const statUnaware = document.getElementById('stat-unaware');
const statAware = document.getElementById('stat-aware');
const statAdopted = document.getElementById('stat-adopted');
const statStep = document.getElementById('stat-step');

// State
let network = null;
let networkData = { nodes: new vis.DataSet([]), edges: new vis.DataSet([]) };
let isPlaying = false;
let playInterval = null;

// Update UI values
function updateLabels() {
    valNumNodes.textContent = numNodesInput.value;
    valInitialSeeds.textContent = initialSeedsInput.value;
    valAwarenessThreshold.textContent = awarenessThresholdInput.value;
    valAdoptionThreshold.textContent = adoptionThresholdInput.value;
}

[numNodesInput, initialSeedsInput, awarenessThresholdInput, adoptionThresholdInput].forEach(input => {
    input.addEventListener('input', updateLabels);
});

// Initialize Network
function initNetwork(data) {
    const container = document.getElementById('network');

    // Transform data for Vis.js
    const nodes = data.nodes.map(n => ({
        id: n.id,
        label: '', // No label to keep it clean, or n.id.toString()
        color: getColor(n.state),
        size: n.state === 'adopted' ? 15 : 10
    }));

    const edges = data.edges.map(e => ({
        from: e.from,
        to: e.to,
        color: { color: '#ddd' }
    }));

    networkData.nodes.clear();
    networkData.nodes.add(nodes);
    networkData.edges.clear();
    networkData.edges.add(edges);

    const options = {
        nodes: {
            shape: 'dot',
            borderWidth: 1
        },
        physics: {
            stabilization: false,
            barnesHut: {
                gravitationalConstant: -2000,
                springConstant: 0.04,
                springLength: 95
            }
        },
        interaction: {
            dragNodes: true,
            zoomView: true,
            dragView: true
        }
    };

    if (network) {
        network.destroy();
    }
    network = new vis.Network(container, networkData, options);

    updateStats(data);
}

function getColor(state) {
    switch (state) {
        case 'unaware': return '#cccccc';
        case 'aware': return '#ffc107';
        case 'adopted': return '#28a745';
        default: return '#cccccc';
    }
}

function updateStats(data) {
    statUnaware.textContent = data.stats.unaware;
    statAware.textContent = data.stats.aware;
    statAdopted.textContent = data.stats.adopted;
    statStep.textContent = data.step;
}

function updateGraph(data) {
    // Update existing nodes efficiently
    const updates = data.nodes.map(n => ({
        id: n.id,
        color: getColor(n.state),
        size: n.state === 'adopted' ? 15 : 10
    }));
    networkData.nodes.update(updates);
    updateStats(data);
}

// API Calls
async function initSimulation() {
    const params = {
        num_nodes: parseInt(numNodesInput.value),
        min_neighbors: parseInt(minNeighborsInput.value),
        max_neighbors: parseInt(maxNeighborsInput.value),
        awareness_threshold: parseInt(awarenessThresholdInput.value),
        adoption_threshold: parseInt(adoptionThresholdInput.value),
        initial_seeds: parseInt(initialSeedsInput.value)
    };

    try {
        const response = await fetch('/api/init', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(params)
        });
        const data = await response.json();
        initNetwork(data);
        stopPlay();
    } catch (error) {
        console.error('Error initializing:', error);
    }
}

async function stepSimulation() {
    try {
        const response = await fetch('/api/step', { method: 'POST' });
        const data = await response.json();
        updateGraph(data);

        // Stop if no changes? (Optional optimization)
    } catch (error) {
        console.error('Error stepping:', error);
    }
}

// Event Listeners
btnInit.addEventListener('click', initSimulation);
btnStep.addEventListener('click', stepSimulation);

btnPlay.addEventListener('click', () => {
    if (isPlaying) {
        stopPlay();
    } else {
        startPlay();
    }
});

function startPlay() {
    isPlaying = true;
    btnPlay.textContent = 'Pause';
    playInterval = setInterval(stepSimulation, 500);
}

function stopPlay() {
    isPlaying = false;
    btnPlay.textContent = 'Auto Play';
    clearInterval(playInterval);
}

// Initial load
updateLabels();
// Don't auto-init to let user choose settings first, or maybe init with defaults?
// initSimulation(); 
