import unittest
from sim.map import is_adjacent, get_adjacent_rooms
from sim.state import Room

class TestMap(unittest.TestCase):
    def test_adjacency(self):
        self.assertTrue(is_adjacent(Room.BRIDGE, Room.HALL))
        self.assertTrue(is_adjacent(Room.BRIDGE, Room.NAVIGATION))
        self.assertFalse(is_adjacent(Room.BRIDGE, Room.ENGINE))

    def test_get_adjacent(self):
        adj = get_adjacent_rooms(Room.BRIDGE)
        self.assertIn(Room.HALL, adj)
        self.assertIn(Room.NAVIGATION, adj)
        self.assertEqual(len(adj), 2)

if __name__ == '__main__':
    unittest.main()