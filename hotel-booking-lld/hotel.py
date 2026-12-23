from rooms import DoubleRoom, Room, SingleRoom, SuiteRoom

RoomType = type[SingleRoom] | type[DoubleRoom] | type[SuiteRoom]


class Hotel:
    def __init__(self, name: str, city: str) -> None:
        self.name = name
        self.city = city
        self.rooms: list[Room] = []

    def add_room(self, room_type: RoomType) -> Room:
        room = room_type(101 + len(self.rooms))  # Composition: created inside
        self.rooms.append(room)
        return room

    def rooms_of(self, room_type: RoomType) -> list[Room]:
        return [room for room in self.rooms if isinstance(room, room_type)]
