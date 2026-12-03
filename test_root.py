"""Корень сайта:  python -m unittest test_root  (из корня репозитория)."""

import os
import unittest

import make_root


class Root(unittest.TestCase):
    def setUp(self):
        with open(make_root.TARGET, encoding="utf-8") as f:
            self.html = f.read()

    def test_root_shows_a58_without_redirect(self):
        self.assertNotIn('http-equiv="refresh"', self.html)
        self.assertNotIn("location.replace", self.html)
        self.assertIn("Genome of A58", self.html)

    def test_root_is_up_to_date_with_a58(self):
        self.assertEqual(self.html, make_root.build(), "run: python make_root.py")

    def test_root_loads_a58_data(self):
        self.assertIn('src="roads/a58/data.js"', self.html)
        self.assertTrue(os.path.exists(os.path.join(make_root.HERE, "roads", "a58", "data.js")))


if __name__ == "__main__":
    unittest.main()
