from sim.engine import SimulationEngine
from sim.logger import Logger
from sim.viewer import ConsoleViewer
import sys

viewer = ConsoleViewer(verbose=False)
logger = Logger('simulation_verbose.db')
engine = SimulationEngine(logger, viewer)

print("=" * 70)
print("DAY 1: Verbose execution to track task completion")
print("=" * 70)

# Capture task state BEFORE run_day clears it
engine.state.tasks_before_day = None

# Monkey patch run_end_of_day to capture state before clearing
original_run_end_of_day = engine.run_end_of_day
def patched_run_end_of_day():
    engine.tasks_before_clear = [(t.id, t.room.value, t.assigned_to.value if t.assigned_to else None, t.completed, t.failed, t.attempted) for t in engine.state.tasks]
    original_run_end_of_day()
engine.run_end_of_day = patched_run_end_of_day

engine.run_day(1)

# Print detailed task and action analysis BEFORE tasks are cleared
print("\n[TASK STATE BEFORE END-OF-DAY CLEAR]")
for task_id, room, assigned_to, completed, failed, attempted in engine.tasks_before_clear:
    status = "COMPLETED" if completed else ("FAILED" if failed else ("ATTEMPTED" if attempted else "PENDING"))
    print(f"  {task_id}: room={room}, assigned_to={assigned_to}, status={status}")

# Check agent locations at end of day
print("\n[AGENT LOCATIONS]")
for agent in engine.state.agents:
    print(f"  {agent.agent.value}: {agent.location.value}")

# Check ship health
print(f"\n[SHIP HEALTH: {engine.state.ship_health}]")

logger.close()

print("\n" + "=" * 70)

