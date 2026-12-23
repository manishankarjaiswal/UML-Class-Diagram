from rate_limiter import RateLimiter
from request import Request

OK = 200
TOO_MANY_REQUESTS = 429


class ApiServer:
    def __init__(self, limiter: RateLimiter) -> None:
        self.limiter = limiter  # Association: saved, not owned

    def handle(self, request: Request) -> int:  # Dependency: used, not saved
        if not self.limiter.allow(request):
            return TOO_MANY_REQUESTS
        return OK  # A real server would do the work here
