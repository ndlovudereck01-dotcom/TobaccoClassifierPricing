// ---- LIVE CLOCK ----
function updateClock() {
    const now = new Date();
    document.getElementById('live-clock').textContent =
        now.toLocaleTimeString('en-ZA', { hour12: false });
}
setInterval(updateClock, 1000);
updateClock();

// ---- ZONE INVENTORY WEBSOCKET ----
const wsProtocol = location.protocol === 'https:' ? 'wss' : 'ws';
const inventorySocket = new WebSocket(wsProtocol + '://' + location.host + '/ws/inventory/');

inventorySocket.onmessage = function(e) {
    const data = JSON.parse(e.data);
    renderZoneCards(data);
};

inventorySocket.onclose = function() {
    console.log('WebSocket closed, retrying in 5s...');
    setTimeout(() => location.reload(), 5000);
};

function renderZoneCards(counts) {
    const container = document.getElementById('zone-cards-container');
    container.innerHTML = '';
    // Define colors per zone (customize as needed)
    const colorMap = {
        'Auction Floor': 'primary',
        'Warehouse A': 'success',
        'Warehouse B': 'info',
        'Loading Dock': 'warning'
    };
    for (const [zoneName, count] of Object.entries(counts)) {
        const bgClass = colorMap[zoneName] || 'secondary';
        const card = `
            <div class="col-12 col-sm-6 col-xl-3 mb-3">
                <div class="card text-white bg-${bgClass} zone-card shadow">
                    <div class="card-body">
                        <h5 class="card-title">${zoneName}</h5>
                        <p class="zone-count mb-0">${count}</p>
                        <small>Bales</small>
                    </div>
                </div>
            </div>
        `;
        container.innerHTML += card;
    }
}

// ---- RECENT MOVEMENTS (polling) ----
async function fetchMovements() {
    try {
        const response = await fetch('/api/movements/');
        const data = await response.json();
        renderMovements(data.slice(0, 20)); // last 20
        document.getElementById('movement-count').textContent = data.length;
    } catch (err) {
        console.error('Failed to fetch movements:', err);
    }
}

function renderMovements(movements) {
    const tbody = document.getElementById('movements-table-body');
    const noDataMsg = document.getElementById('no-movements');
    tbody.innerHTML = '';

    if (movements.length === 0) {
        noDataMsg.style.display = 'block';
        return;
    }
    noDataMsg.style.display = 'none';

    movements.forEach(mov => {
        let confClass = 'confidence-low';
        if (mov.confidence >= 0.9) confClass = 'confidence-high';
        else if (mov.confidence >= 0.7) confClass = 'confidence-mid';

        const time = new Date(mov.detected_at).toLocaleTimeString('en-ZA', { hour12: false });
        const fromZone = mov.from_zone_name || '—';
        const toZone = mov.to_zone_name;
        const human = mov.human_track_id ? '#' + mov.human_track_id : '—';
        const linked = mov.linked_transaction ? '✅ Lot ' + mov.linked_transaction : '—';

        const row = `
            <tr>
                <td>${time}</td>
                <td><strong>${mov.bale_id}</strong></td>
                <td>${fromZone} → ${toZone}</td>
                <td class="${confClass}">${(mov.confidence * 100).toFixed(0)}%</td>
                <td>${human}</td>
                <td>${linked}</td>
            </tr>
        `;
        tbody.innerHTML += row;
    });
}

// ---- AUCTION SALES (polling) ----
async function fetchSales() {
    try {
        const response = await fetch('/api/auction-sales/');
        const data = await response.json();
        renderSales(data.slice(0, 10));
    } catch (err) {
        console.error('Failed to fetch sales:', err);
    }
}

function renderSales(sales) {
    const list = document.getElementById('sales-list');
    list.innerHTML = '';
    if (sales.length === 0) {
        list.innerHTML = '<li class="list-group-item text-muted">No recent sales</li>';
        return;
    }
    sales.forEach(sale => {
        const time = new Date(sale.sold_at).toLocaleTimeString('en-ZA', { hour12: false });
        const item = `
            <li class="list-group-item d-flex justify-content-between align-items-start">
                <div class="me-auto">
                    <div class="fw-bold">${sale.bale_id}</div>
                    Lot ${sale.lot_number} · ${sale.buyer}
                </div>
                <span class="badge bg-success rounded-pill">$${sale.price}</span>
                <small class="text-muted ms-2">${time}</small>
            </li>
        `;
        list.innerHTML += item;
    });
}

// ---- OCR ALERTS (extracted from movements) ----
async function checkAlerts() {
    // Reuse the same movements data, but filter for low confidence
    try {
        const response = await fetch('/api/movements/');
        const movements = await response.json();
        const lowConf = movements.filter(m => m.confidence < 0.7).slice(0, 10);
        const alertsList = document.getElementById('alerts-list');
        alertsList.innerHTML = '';
        if (lowConf.length === 0) {
            alertsList.innerHTML = '<li class="list-group-item text-muted">No low-confidence reads</li>';
            return;
        }
        lowConf.forEach(mov => {
            const item = `
                <li class="list-group-item d-flex justify-content-between align-items-center">
                    <span>${mov.bale_id} – ${(mov.confidence*100).toFixed(0)}% conf.</span>
                    <small>${new Date(mov.detected_at).toLocaleTimeString()}</small>
                </li>
            `;
            alertsList.innerHTML += item;
        });
    } catch (err) {
        console.error('Alert check failed:', err);
    }
}

// ---- INITIAL LOAD & PERIODIC REFRESH ----
fetchMovements();
fetchSales();
checkAlerts();
setInterval(fetchMovements, 5000);  // update every 5 seconds
setInterval(fetchSales, 10000);
setInterval(checkAlerts, 30000);    // alerts every 30s