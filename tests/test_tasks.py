import unittest
from sim.tasks import generate_daily_tasks, resolve_task
from sim.state import Task, Room

class TestTasks(unittest.TestCase):
    def test_generate_tasks(self):
        tasks = generate_daily_tasks()
        self.assertEqual(len(tasks), 3)
        for task in tasks:
            self.assertIsInstance(task, Task)
            self.assertIn(task.room, list(Room))

    def test_resolve_task(self):
        task = Task("1", Room.BRIDGE, "test")
        self.assertTrue(resolve_task(task, False))
        self.assertFalse(resolve_task(task, True))

if __name__ == '__main__':
    unittest.main()