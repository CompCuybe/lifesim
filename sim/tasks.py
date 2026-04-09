import random
from .state import Task, Room

def generate_daily_tasks() -> list[Task]:
    rooms = list(Room)
    selected_rooms = random.sample(rooms, 3)
    tasks = []
    for i, room in enumerate(selected_rooms):
        task_id = f"task_{i+1}"
        description = f"Perform maintenance in {room.value}: pull lever A, then B, then C."
        tasks.append(Task(id=task_id, room=room, description=description))
    return tasks

def resolve_task(task: Task, rng_failure: bool = False) -> bool:
    if rng_failure:
        return False
    # In version 1, no other failures
    return True