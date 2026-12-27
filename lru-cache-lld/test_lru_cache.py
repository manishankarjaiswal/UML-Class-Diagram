"""Run with: python3 -m unittest"""

import io
import random
import unittest
from contextlib import redirect_stdout

from linked_list import LinkedList
from lru_cache import LRUCache
from main import main
from ordered_dict_cache import OrderedDictCache


class LinkedListTests(unittest.TestCase):
    def setUp(self):
        self.items = LinkedList()
        self.a, self.b, self.c = (self.items.add_first(key, "") for key in "ABC")

    def test_newest_is_first(self):
        self.assertEqual(self.items.keys(), ["C", "B", "A"])

    def test_any_node_can_be_removed(self):
        for name, expected in (("a", "CB"), ("b", "CA"), ("c", "BA")):
            with self.subTest(removed=name):
                self.setUp()
                self.items.remove(getattr(self, name))
                self.assertEqual(self.items.keys(), list(expected))

    def test_links_also_work_backwards(self):
        self.items.remove(self.b)
        self.assertEqual(self.items.remove_last().key, "A")
        self.assertEqual(self.items.remove_last().key, "C")
        self.assertEqual(self.items.keys(), [])

    def test_removing_the_last_node(self):
        self.assertIs(self.items.remove_last(), self.a)
        self.assertEqual(self.items.keys(), ["C", "B"])

    def test_empty_list_has_no_last_node(self):
        with self.assertRaises(ValueError):
            LinkedList().remove_last()


class CacheRules:
    """The same rules for both caches. Each class below says which cache to test."""

    def setUp(self):
        self.cache = self.make_cache(2)
        self.cache.put("A", "Apple")
        self.cache.put("B", "Ball")

    def test_missing_key_gives_none(self):
        self.assertIsNone(self.cache.get("Z"))

    def test_oldest_item_is_removed_when_full(self):
        self.cache.put("C", "Cat")
        self.assertIsNone(self.cache.get("A"))
        self.assertEqual(self.cache.keys(), ["C", "B"])

    def test_reading_an_item_keeps_it(self):
        self.assertEqual(self.cache.get("A"), "Apple")
        self.cache.put("C", "Cat")
        self.assertEqual(self.cache.keys(), ["C", "A"])

    def test_updating_an_item_keeps_it_and_removes_nothing(self):
        self.cache.put("A", "Ant")
        self.assertEqual(self.cache.keys(), ["A", "B"])
        self.assertEqual(self.cache.get("A"), "Ant")

    def test_cache_with_one_place(self):
        cache = self.make_cache(1)
        cache.put("A", "Apple")
        cache.put("B", "Ball")
        self.assertEqual(cache.keys(), ["B"])

    def test_capacity_must_be_at_least_one(self):
        for capacity in (0, -1):
            with self.subTest(capacity=capacity), self.assertRaises(ValueError):
                self.make_cache(capacity)

    def test_matches_a_simple_model_after_many_random_steps(self):
        picker = random.Random(1)
        cache, model = self.make_cache(3), []  # The model is a slow, simple list
        for step in range(2000):
            key = picker.choice("ABCDEF")
            old_value = dict(model).get(key)
            if picker.random() < 0.5:
                self.assertEqual(cache.get(key), old_value)
                new_value = old_value
            else:
                new_value = str(step)
                cache.put(key, new_value)
            if new_value is not None:
                others = [item for item in model if item[0] != key]
                model = [(key, new_value), *others][:3]
            self.assertEqual(cache.keys(), [key for key, _ in model])


class LRUCacheTests(CacheRules, unittest.TestCase):
    make_cache = LRUCache


class OrderedDictCacheTests(CacheRules, unittest.TestCase):
    make_cache = OrderedDictCache


class DemoTests(unittest.TestCase):
    def test_demo_runs(self):
        output = io.StringIO()
        with redirect_stdout(output):
            main()
        self.assertIn("Order: D, A, C", output.getvalue())


if __name__ == "__main__":
    unittest.main()
