from limit import Limit
from request import Request


class RateLimiter:
    def __init__(
        self, limit_type: type[Limit], max_requests: int, seconds: float
    ) -> None:
        if max_requests < 1 or seconds <= 0:
            raise ValueError("The limit and the seconds must be more than zero")
        self.limit_type = limit_type
        self.max_requests = max_requests
        self.seconds = seconds
        self.limits: dict[str, Limit] = {}

    def allow(self, request: Request) -> bool:  # Dependency: used, not saved
        if request.user not in self.limits:
            limit = self.limit_type(self.max_requests, self.seconds)  # Composition
            self.limits[request.user] = limit
        return self.limits[request.user].allow(request.time)
