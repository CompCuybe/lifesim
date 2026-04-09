from .state import Room

adjacency: dict[Room, list[Room]] = {
    Room.BRIDGE: [Room.HALL, Room.NAVIGATION],
    Room.NAVIGATION: [Room.BRIDGE, Room.ELECTRICAL],
    Room.ELECTRICAL: [Room.NAVIGATION, Room.ENGINE],
    Room.ENGINE: [Room.ELECTRICAL, Room.HALL],
    Room.HALL: [Room.BRIDGE, Room.ENGINE],
}

def is_adjacent(room1: Room, room2: Room) -> bool:
    return room2 in adjacency[room1]

def get_adjacent_rooms(room: Room) -> list[Room]:
    return adjacency[room]