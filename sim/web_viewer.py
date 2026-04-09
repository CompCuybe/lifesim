"""Optional web-based viewer for simulation events.
Requires: pip install flask
"""
import json
from threading import Thread
from queue import Queue
from flask import Flask, render_template_string, jsonify, request
from sim.logger import Logger
from sim.engine import SimulationEngine

class WebViewer:
    def __init__(self, host: str = "localhost", port: int = 5000):
        self.host = host
        self.port = port
        self.events = []
        self.app = Flask(__name__)
        self.event_queue = Queue()
        self._setup_routes()
    
    def _setup_routes(self):
        @self.app.route('/')
        def index():
            return render_template_string(self.get_html())
        
        @self.app.route('/api/events')
        def get_events():
            return jsonify(self.events)
        
        @self.app.route('/api/events/latest')
        def get_latest_events():
            limit = request.args.get('limit', 50, type=int)
            return jsonify(self.events[-limit:])
    
    def log_event(self, event_type: str, data: dict):
        event = {
            'type': event_type,
            'timestamp': len(self.events),
            **data
        }
        self.events.append(event)
    
    def run(self):
        self.app.run(host=self.host, port=self.port, debug=False, use_reloader=False)
    
    @staticmethod
    def get_html():
        return '''
<!DOCTYPE html>
<html>
<head>
    <title>Lifesim - Live Simulation Viewer</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: monospace; background: #1e1e1e; color: #d4d4d4; }
        .container { display: flex; height: 100vh; }
        .sidebar { width: 20%; background: #252526; border-right: 1px solid #3e3e42; padding: 20px; overflow-y: auto; }
        .main { width: 80%; padding: 20px; overflow-y: auto; }
        .event { background: #2d2d30; margin: 8px 0; padding: 12px; border-left: 3px solid #007acc; }
        .day-header { background: #007acc; color: white; padding: 12px; margin: 15px 0 10px 0; font-weight: bold; }
        .phase { color: #ce9178; font-weight: bold; }
        .agent { font-weight: bold; }
        .blue { color: #569cd6; }
        .red { color: #f48771; }
        .orange { color: #dcdcaa; }
        .purple { color: #c586c0; }
        .success { color: #6a9955; }
        .fail { color: #f48771; }
        .emoji { margin-right: 8px; }
    </style>
</head>
<body>
    <div class="container">
        <div class="sidebar">
            <h2>Simulation Stats</h2>
            <div id="stats"></div>
        </div>
        <div class="main" id="events"></div>
    </div>
    
    <script>
        async function loadEvents() {
            const response = await fetch('/api/events/latest?limit=100');
            const events = await response.json();
            const eventsDiv = document.getElementById('events');
            const statsDiv = document.getElementById('stats');
            
            eventsDiv.innerHTML = '';
            events.forEach(e => {
                const el = document.createElement('div');
                el.className = 'event';
                
                if (e.type === 'day_start') {
                    el.className = 'day-header';
                    el.innerHTML = `📅 Day ${e.day} | Health: ${e.health}`;
                } else if (e.type === 'phase') {
                    el.innerHTML = `<span class="phase">▶ ${e.phase}</span>`;
                } else if (e.type === 'agent_action') {
                    const agentClass = e.agent.toLowerCase();
                    el.innerHTML = `<span class="emoji">${e.emoji}</span><span class="agent ${agentClass}">${e.agent.toUpperCase()}</span>: ${e.action}${e.details ? ' - ' + e.details : ''}`;
                } else if (e.type === 'task_result') {
                    const statusClass = e.success ? 'success' : 'fail';
                    const status = e.success ? '✓ SUCCESS' : '✗ FAILED';
                    el.innerHTML = `<span class="emoji">🎯</span><span class="agent ${e.agent.toLowerCase()}">${e.agent.toUpperCase()}</span>: Task ${e.task} <span class="${statusClass}">${status}</span>`;
                } else {
                    el.innerHTML = `${e.type}: ${JSON.stringify(e.data || {})}`;
                }
                
                eventsDiv.appendChild(el);
            });
            
            eventsDiv.scrollTop = eventsDiv.scrollHeight;
        }
        
        // Load events every second
        setInterval(loadEvents, 1000);
        loadEvents();
    </script>
</body>
</html>
        '''

if __name__ == "__main__":
    # Example: Run simulation and view in web browser
    viewer = WebViewer()
    web_thread = Thread(target=viewer.run, daemon=True)
    web_thread.start()
    
    print("Web viewer running at http://localhost:5000")
    print("Starting simulation...")
    
    logger = Logger("simulation.db")
    engine = SimulationEngine(logger)
    
    # TODO: Integrate viewer events into simulation engine
    engine.run_simulation(days=15)
    logger.close()
