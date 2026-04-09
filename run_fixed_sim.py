from sim.engine import SimulationEngine
from sim.logger import Logger
from sim.viewer import ConsoleViewer

viewer = ConsoleViewer(verbose=False)
logger = Logger('simulation_fixed.db')
engine = SimulationEngine(logger, viewer)

print("=" * 70)
print("RUNNING 3-DAY SIMULATION WITH FIXED ENGINE")
print("=" * 70)

# Run 3 days
for day in range(1, 4):
    print(f"\n\n{'='*70}")
    print(f"DAY {day} START")
    print(f"{'='*70}")
    engine.run_day(day)
    
    # Print summary for each day
    completed = sum(1 for t in engine.state.tasks if t.completed)
    failed = sum(1 for t in engine.state.tasks if t.failed)
    print(f"\n[DAY {day} SUMMARY]")
    print(f"  Ship Health: {engine.state.ship_health}")
    print(f"  Tasks Completed: {completed}/3")
    print(f"  Tasks Failed: {failed}/3")
    for task in engine.state.tasks:
        status = "COMPLETED" if task.completed else ("FAILED" if task.failed else "PENDING")
        print(f"    {task.id} in {task.room.value}: {status}")

logger.close()

print("\n" + "=" * 70)
print("SIMULATION COMPLETE")
print("=" * 70)
