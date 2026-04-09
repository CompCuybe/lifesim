from sim.engine import SimulationEngine
from sim.logger import Logger
from sim.viewer import ConsoleViewer

if __name__ == "__main__":
    viewer = ConsoleViewer(verbose=True)
    logger = Logger("simulation.db")
    engine = SimulationEngine(logger, viewer)
    engine.run_simulation(days=15)
    logger.close()