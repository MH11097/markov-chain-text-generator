/**
 * D3.js Graph Visualization for Markov Chain transitions
 */

// DOM Elements
const graphModal = document.getElementById('graph-modal');
const closeModalBtn = document.getElementById('close-modal-btn');
const graphContainer = document.getElementById('graph-container');
const graphWordSelect = document.getElementById('graph-word-select');

// State
let currentGraph = null;
let simulation = null;

// Initialize
function initGraph() {
    closeModalBtn.addEventListener('click', hideGraph);
    graphModal.addEventListener('click', (e) => {
        if (e.target === graphModal) hideGraph();
    });
    graphWordSelect.addEventListener('change', () => {
        loadGraph(graphWordSelect.value || null);
    });
}

async function showGraph() {
    graphModal.classList.remove('hidden');
    await loadGraph(null);
}

function hideGraph() {
    graphModal.classList.add('hidden');
    if (simulation) {
        simulation.stop();
    }
}

async function loadGraph(word) {
    const sample = document.getElementById('sample-select').value;
    const order = document.getElementById('order-slider').value;

    try {
        let url = `/api/graph?sample=${sample}&order=${order}&max_nodes=20`;
        if (word) url += `&word=${encodeURIComponent(word)}`;

        const response = await fetch(url);
        const data = await response.json();

        if (data.error) {
            graphContainer.innerHTML = `<p class="text-red-600 p-4">${data.error}</p>`;
            return;
        }

        currentGraph = data;
        updateWordSelect(data.nodes);
        renderGraph(data);
    } catch (error) {
        graphContainer.innerHTML = `<p class="text-red-600 p-4">Lỗi: ${error.message}</p>`;
    }
}

function updateWordSelect(nodes) {
    const currentValue = graphWordSelect.value;
    graphWordSelect.innerHTML = '<option value="">Tổng quan</option>';

    nodes.forEach(node => {
        const option = document.createElement('option');
        option.value = node.id;
        option.textContent = node.label;
        graphWordSelect.appendChild(option);
    });

    graphWordSelect.value = currentValue;
}

function renderGraph(data) {
    // Clear previous
    graphContainer.innerHTML = '';

    const width = graphContainer.clientWidth;
    const height = graphContainer.clientHeight || 400;

    // Create SVG
    const svg = d3.select(graphContainer)
        .append('svg')
        .attr('width', width)
        .attr('height', height);

    // Arrow marker for directed edges
    svg.append('defs').append('marker')
        .attr('id', 'arrowhead')
        .attr('viewBox', '-0 -5 10 10')
        .attr('refX', 20)
        .attr('refY', 0)
        .attr('orient', 'auto')
        .attr('markerWidth', 6)
        .attr('markerHeight', 6)
        .append('path')
        .attr('d', 'M 0,-5 L 10,0 L 0,5')
        .attr('fill', '#9ca3af');

    // Create links
    const link = svg.append('g')
        .selectAll('line')
        .data(data.edges)
        .enter()
        .append('line')
        .attr('class', 'graph-link')
        .attr('stroke-width', d => Math.max(1, d.probability * 5))
        .attr('marker-end', 'url(#arrowhead)');

    // Create link labels
    const linkLabel = svg.append('g')
        .selectAll('text')
        .data(data.edges)
        .enter()
        .append('text')
        .attr('class', 'graph-link-label')
        .text(d => (d.probability * 100).toFixed(0) + '%');

    // Create nodes
    const node = svg.append('g')
        .selectAll('g')
        .data(data.nodes)
        .enter()
        .append('g')
        .attr('class', 'graph-node')
        .call(d3.drag()
            .on('start', dragstarted)
            .on('drag', dragged)
            .on('end', dragended));

    // Node circles
    node.append('circle')
        .attr('r', d => Math.max(15, Math.min(30, 10 + d.frequency / 5)));

    // Node labels
    node.append('text')
        .text(d => d.label.length > 8 ? d.label.substring(0, 8) + '...' : d.label)
        .attr('dy', 4);

    // Tooltip
    const tooltip = d3.select('body')
        .append('div')
        .attr('class', 'tooltip')
        .style('opacity', 0);

    node.on('mouseover', (event, d) => {
        tooltip.transition().duration(200).style('opacity', 1);
        tooltip.html(`<strong>${d.label}</strong><br>Frequency: ${d.frequency}`)
            .style('left', (event.pageX + 10) + 'px')
            .style('top', (event.pageY - 10) + 'px');
    })
    .on('mouseout', () => {
        tooltip.transition().duration(500).style('opacity', 0);
    })
    .on('click', (event, d) => {
        graphWordSelect.value = d.id;
        loadGraph(d.id);
    });

    // Create simulation
    simulation = d3.forceSimulation(data.nodes)
        .force('link', d3.forceLink(data.edges)
            .id(d => d.id)
            .distance(100))
        .force('charge', d3.forceManyBody().strength(-300))
        .force('center', d3.forceCenter(width / 2, height / 2))
        .force('collision', d3.forceCollide().radius(40));

    simulation.on('tick', () => {
        link
            .attr('x1', d => d.source.x)
            .attr('y1', d => d.source.y)
            .attr('x2', d => d.target.x)
            .attr('y2', d => d.target.y);

        linkLabel
            .attr('x', d => (d.source.x + d.target.x) / 2)
            .attr('y', d => (d.source.y + d.target.y) / 2);

        node.attr('transform', d => `translate(${d.x},${d.y})`);
    });

    // Drag functions
    function dragstarted(event, d) {
        if (!event.active) simulation.alphaTarget(0.3).restart();
        d.fx = d.x;
        d.fy = d.y;
    }

    function dragged(event, d) {
        d.fx = event.x;
        d.fy = event.y;
    }

    function dragended(event, d) {
        if (!event.active) simulation.alphaTarget(0);
        d.fx = null;
        d.fy = null;
    }
}

// Initialize when DOM is ready
document.addEventListener('DOMContentLoaded', initGraph);
