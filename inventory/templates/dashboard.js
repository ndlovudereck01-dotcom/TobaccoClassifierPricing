const wsScheme = window.location.protocol === 'https:' ? 'wss' : 'ws';
const socket = new WebSocket(wsScheme + '://' + window.location.host + '/ws/inventory/');

socket.onmessage = function(e) {
    const data = JSON.parse(e.data);
    for (const [zone, count] of Object.entries(data)) {
        const element = document.getElementById('count-' + zone);
        if (element) {
            element.textContent = count;
        }
    }
};

socket.onclose = function() {
    console.log('WebSocket closed, retrying in 5s...');
    setTimeout(() => location.reload(), 5000);
};