from limit import Limit

TINY = 1e-9  # Computers round decimals, so 0.9999999999 counts as 1


class TokenBucket(Limit):  # Inheritance: TokenBucket is a Limit
    def __init__(self, max_requests: int, seconds: float) -> None:
        super().__init__(max_requests, seconds)
        self.tokens = float(max_requests)  # The bucket starts full
        self.last_time = 0.0

    def allow(self, time: float) -> bool:
        new_tokens = (time - self.last_time) * self.max_requests / self.seconds
        tokens = min(self.max_requests, self.tokens + new_tokens)
        if tokens < 1 - TINY:
            return False
        self.tokens = tokens - 1
        self.last_time = time
        return True
