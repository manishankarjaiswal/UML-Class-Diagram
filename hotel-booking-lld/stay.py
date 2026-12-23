from datetime import date


class Stay:
    def __init__(self, arrive: date, leave: date) -> None:
        if leave <= arrive:
            raise ValueError("The leaving date must be after the arriving date")
        self.arrive = arrive
        self.leave = leave

    def nights(self) -> int:
        return (self.leave - self.arrive).days

    def overlaps(self, other: "Stay") -> bool:
        return self.arrive < other.leave and other.arrive < self.leave
