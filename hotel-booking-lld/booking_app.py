from booking import Booking
from guest import Guest
from hotel import Hotel, RoomType
from pricing import PricingStrategy
from rooms import Room
from stay import Stay


class BookingApp:
    def __init__(self, pricing: PricingStrategy) -> None:
        self.pricing = pricing  # Association: saved, not owned
        self.hotels: list[Hotel] = []
        self.bookings: list[Booking] = []

    def add_hotel(self, hotel: Hotel) -> None:
        self.hotels.append(hotel)  # Aggregation: created outside

    def find_hotels(self, city: str) -> list[Hotel]:
        return [hotel for hotel in self.hotels if hotel.city == city]

    def is_free(self, room: Room, stay: Stay) -> bool:
        return not any(booking.blocks(room, stay) for booking in self.bookings)

    def find_room(self, hotel: Hotel, room_type: RoomType, stay: Stay) -> Room:
        for room in hotel.rooms_of(room_type):
            if self.is_free(room, stay):
                return room
        raise ValueError("No room is free for these dates")

    def book(
        self, guest: Guest, hotel: Hotel, room_type: RoomType, stay: Stay
    ) -> Booking:
        room = self.find_room(hotel, room_type, stay)
        amount = self.pricing.price(room, stay.nights())
        booking_id = len(self.bookings) + 1
        booking = Booking(booking_id, guest, room, stay, amount)  # Composition
        self.bookings.append(booking)
        return booking
