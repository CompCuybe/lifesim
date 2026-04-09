from flask import Flask, request, render_template_string
import json
import os
from sim.save_load import load_state

app = Flask(__name__)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Lifesim Viewer</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; }
        .section { margin-bottom: 20px; }
        .agent { color: blue; }
        .task { color: green; }
        .room { color: red; }
    </style>
</head>
<body>
    <h1>Lifesim Web Viewer - Simulation Stats</h1>
    <form method="get">
        Run ID: <input type="text" name="run_id" value="{{ run_id }}">
        Day: <input type="text" name="day" value="{{ day }}">
        <input type="submit" value="Load">
    </form>
    {% if state %}
    <div class="section">
        <h2>Day {{ state.day }}, Phase: {{ state.phase.value }}, Health: {{ state.ship_health }}</h2>
        <h3>Leader: {{ state.leader.value }}</h3>
    </div>
    <div class="section">
        <h3>Agents</h3>
        <ul>
        {% for agent in state.agents %}
            <li class="agent">{{ agent.agent.value }} in {{ agent.location.value }}</li>
        {% endfor %}
        </ul>
    </div>
    <div class="section">
        <h3>Tasks</h3>
        <ul>
        {% for task in state.tasks %}
            <li class="task">{{ task.id }}: {{ task.description }} in {{ task.room.value }} - Assigned to {{ task.assigned_to.value if task.assigned_to else 'None' }} - Completed: {{ task.completed }}, Failed: {{ task.failed }}</li>
        {% endfor %}
        </ul>
    </div>
    <div class="section">
        <h3>Public Log</h3>
        <pre>{{ state.public_log | join('\n') }}</pre>
    </div>
    {% else %}
    <p>No state loaded. Enter Run ID and Day to load simulation stats.</p>
    {% endif %}
</body>
</html>
"""

@app.route('/')
def index():
    run_id = request.args.get('run_id', '')
    day = request.args.get('day', 'final')
    state = None
    if run_id:
        filename = f"saves/{run_id}/day_{day}.json" if day != 'final' else f"saves/{run_id}/final.json"
        if os.path.exists(filename):
            state = load_state(filename)
    return render_template_string(HTML_TEMPLATE, run_id=run_id, day=day, state=state)

if __name__ == '__main__':
    app.run(debug=True, host='localhost', port=5000)