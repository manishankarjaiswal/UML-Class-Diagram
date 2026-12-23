from limit import Limit


class FixedWindow(Limit):  # Inheritance: FixedWindow is a Limit
    def __init__(self, max_requests: int, seconds: float) -> None:
        super().__init__(max_requests, seconds)
        self.window = 0
        self.count = 0

    def allow(self, time: float) -> bool:
        window = int(time // self.seconds)
        if window != self.window:  # A new window starts, so count from zero
            self.window = window
            self.count = 0
        if self.count >= self.max_requests:
            return False
        self.count += 1
        return True
