from datetime import datetime

from booking import Booking
from customer import Customer
from movie import Movie
from pricing import PricingStrategy
from show import Show
from theatre import Screen, Theatre


class BookMyShow:
    def __init__(self, pricing: PricingStrategy) -> None:
        self.pricing = pricing  # Association: saved, not owned
        self.theatres: list[Theatre] = []
        self.shows: list[Show] = []
        self.bookings: list[Booking] = []

    def add_theatre(self, theatre: Theatre) -> None:
        self.theatres.append(theatre)  # Aggregation: created outside

    def add_show(self, movie: Movie, screen: Screen, start_time: datetime) -> Show:
        show = Show(movie, screen, start_time)  # Composition
        self.shows.append(show)
        return show

    def find_theatres(self, city: str) -> list[Theatre]:
        return [theatre for theatre in self.theatres if theatre.city == city]

    def find_shows(self, title: str) -> list[Show]:
        return [show for show in self.shows if show.movie.title == title]

    def book(self, customer: Customer, show: Show, seat_names: list[str]) -> Booking:
        show_seats = show.hold_seats(seat_names)
        amount = sum(self.pricing.price(s.seat) for s in show_seats)
        booking_id = len(self.bookings) + 1
        booking = Booking(booking_id, customer, show, show_seats, amount)  # Composition
        self.bookings.append(booking)
        return booking
