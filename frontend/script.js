// DOM Elements
const simModeSelect = document.getElementById('sim-mode');
const numNodesInput = document.getElementById('num-nodes');

// Awareness Inputs
const minNeighborsInput = document.getElementById('min-neighbors');
const maxNeighborsInput = document.getElementById('max-neighbors');
const initialSeedsInput = document.getElementById('initial-seeds');
const awarenessThresholdInput = document.getElementById('awareness-threshold');
const adoptionThresholdInput = document.getElementById('adoption-threshold');

// Echo Chamber Inputs
const numCommunitiesInput = document.getElementById('num-communities');
const pIntraInput = document.getElementById('p-intra');
const pInterInput = document.getElementById('p-inter');
const influenceThresholdInput = document.getElementById('influence-threshold');

// Value Labels
const valNumNodes = document.getElementById('val-num-nodes');
const valInitialSeeds = document.getElementById('val-initial-seeds');
const valAwarenessThreshold = document.getElementById('val-awareness-threshold');
const valAdoptionThreshold = document.getElementById('val-adoption-threshold');
const valNumCommunities = document.getElementById('val-num-communities');
const valPIntra = document.getElementById('val-p-intra');
const valPInter = document.getElementById('val-p-inter');
const valInfluenceThreshold = document.getElementById('val-influence-threshold');

// Containers
const controlsAwareness = document.getElementById('controls-awareness');
const controlsEchoChamber = document.getElementById('controls-echo-chamber');
const statsAwareness = document.getElementById('stats-awareness');
const statsEchoChamber = document.getElementById('stats-echo-chamber');
const legendAwareness = document.getElementById('legend-awareness');
const legendEchoChamber = document.getElementById('legend-echo-chamber');

// Buttons
const btnInit = document.getElementById('btn-init');
const btnStep = document.getElementById('btn-step');
const btnPlay = document.getElementById('btn-play');

// Stats
const statUnaware = document.getElementById('stat-unaware');
const statAware = document.getElementById('stat-aware');
const statAdopted = document.getElementById('stat-adopted');
const statRed = document.getElementById('stat-red');
const statBlue = document.getElementById('stat-blue');
const statNeutral = document.getElementById('stat-neutral');
const statStep = document.getElementById('stat-step');

// State
let network = null;
let networkData = { nodes: new vis.DataSet([]), edges: new vis.DataSet([]) };
let isPlaying = false;
let playInterval = null;

// Update UI values
function updateLabels() {
    valNumNodes.textContent = numNodesInput.value;

    // Awareness
    valInitialSeeds.textContent = initialSeedsInput.value;
    valAwarenessThreshold.textContent = awarenessThresholdInput.value;
    valAdoptionThreshold.textContent = adoptionThresholdInput.value;

    // Echo Chamber
    valNumCommunities.textContent = numCommunitiesInput.value;
    valPIntra.textContent = pIntraInput.value;
    valPInter.textContent = pInterInput.value;
    valInfluenceThreshold.textContent = influenceThresholdInput.value;
}

[numNodesInput, initialSeedsInput, awarenessThresholdInput, adoptionThresholdInput,
    numCommunitiesInput, pIntraInput, pInterInput, influenceThresholdInput].forEach(input => {
        input.addEventListener('input', updateLabels);
    });

// Mode Switching
function toggleMode() {
    const mode = simModeSelect.value;
    if (mode === 'awareness') {
        controlsAwareness.style.display = 'block';
        controlsEchoChamber.style.display = 'none';
        statsAwareness.style.display = 'block';
        statsEchoChamber.style.display = 'none';
        legendAwareness.style.display = 'block';
        legendEchoChamber.style.display = 'none';
    } else {
        controlsAwareness.style.display = 'none';
        controlsEchoChamber.style.display = 'block';
        statsAwareness.style.display = 'none';
        statsEchoChamber.style.display = 'block';
        legendAwareness.style.display = 'none';
        legendEchoChamber.style.display = 'block';
    }
}

simModeSelect.addEventListener('change', toggleMode);

// Initialize Network
function initNetwork(data) {
    const container = document.getElementById('network');

    // Transform data for Vis.js
    const nodes = data.nodes.map(n => ({
        id: n.id,
        label: '',
        color: getColor(n.state),
        size: (n.state === 'adopted' || n.state === 'red' || n.state === 'blue') ? 15 : 10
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
        case 'red': return '#ff4d4d';
        case 'blue': return '#4d79ff';
        case 'neutral': return '#cccccc';
        default: return '#cccccc';
    }
}

function updateStats(data) {
    statStep.textContent = data.step;

    if (data.stats.unaware !== undefined) {
        statUnaware.textContent = data.stats.unaware;
        statAware.textContent = data.stats.aware;
        statAdopted.textContent = data.stats.adopted;
    } else if (data.stats.red !== undefined) {
        statRed.textContent = data.stats.red;
        statBlue.textContent = data.stats.blue;
        statNeutral.textContent = data.stats.neutral;
    }
}

function updateGraph(data) {
    // Update existing nodes efficiently
    const updates = data.nodes.map(n => ({
        id: n.id,
        color: getColor(n.state),
        size: (n.state === 'adopted' || n.state === 'red' || n.state === 'blue') ? 15 : 10
    }));
    networkData.nodes.update(updates);
    updateStats(data);
}

// API Calls
async function initSimulation() {
    const mode = simModeSelect.value;
    let params = {
        mode: mode,
        num_nodes: parseInt(numNodesInput.value)
    };

    if (mode === 'awareness') {
        params.min_neighbors = parseInt(minNeighborsInput.value);
        params.max_neighbors = parseInt(maxNeighborsInput.value);
        params.awareness_threshold = parseInt(awarenessThresholdInput.value);
        params.adoption_threshold = parseInt(adoptionThresholdInput.value);
        params.initial_seeds = parseInt(initialSeedsInput.value);
    } else {
        params.num_communities = parseInt(numCommunitiesInput.value);
        params.p_intra = parseFloat(pIntraInput.value);
        params.p_inter = parseFloat(pInterInput.value);
        params.influence_threshold = parseInt(influenceThresholdInput.value);
    }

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
toggleMode();
