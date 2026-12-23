from api_server import ApiServer
from fixed_window import FixedWindow
from rate_limiter import RateLimiter
from request import Request
from sliding_window import SlidingWindow
from token_bucket import TokenBucket

TIMES = (50, 55, 58, 59, 61, 75, 110)


def show_row(name: str, cells: list[int]) -> None:
    print(f"{name:13}" + "".join(f"{cell:5}" for cell in cells))


def main() -> None:
    show_row("Second", list(TIMES))
    for limit_type in (FixedWindow, SlidingWindow, TokenBucket):
        server = ApiServer(RateLimiter(limit_type, 3, 60))
        answers = [server.handle(Request("Asha", time)) for time in TIMES]
        show_row(limit_type.__name__, answers)

    server = ApiServer(RateLimiter(TokenBucket, 1, 60))
    print(f"Asha: {server.handle(Request('Asha', 0))}")
    print(f"Asha again: {server.handle(Request('Asha', 1))}")
    print(f"Ravi: {server.handle(Request('Ravi', 1))}")


if __name__ == "__main__":
    main()
