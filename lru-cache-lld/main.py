from lru_cache import LRUCache


def show_order(cache: LRUCache) -> None:
    print(f"Order: {', '.join(cache.keys())}")


def main() -> None:
    cache = LRUCache(3)
    cache.put("A", "Apple")
    cache.put("B", "Ball")
    cache.put("C", "Cat")
    show_order(cache)

    print(f"Read A: {cache.get('A')}")
    show_order(cache)

    print("Add D")
    cache.put("D", "Dog")
    show_order(cache)
    print(f"Read B: {cache.get('B')}")


if __name__ == "__main__":
    main()
