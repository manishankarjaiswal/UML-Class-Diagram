from collections import deque

from limit import Limit


class SlidingWindow(Limit):  # Inheritance: SlidingWindow is a Limit
    def __init__(self, max_requests: int, seconds: float) -> None:
        super().__init__(max_requests, seconds)
        self.times: deque[float] = deque()

    def allow(self, time: float) -> bool:
        while self.times and self.times[0] <= time - self.seconds:
            self.times.popleft()  # Too old, so forget it
        if len(self.times) >= self.max_requests:
            return False
        self.times.append(time)
        return True
