import unittest

from shop.checkout import checkout


class CheckoutTest(unittest.TestCase):
    def test_small_cart_pays_shipping(self):
        self.assertEqual(checkout([("mug", 1)])["total"], 1695)

    def test_large_cart_ships_free(self):
        self.assertEqual(checkout([("tee", 3)])["shipping"], 0)

    def test_cart_of_exactly_threshold_ships_free(self):
        # 2 tees (5000) hit the free-shipping threshold exactly.
        self.assertEqual(checkout([("tee", 2)])["shipping"], 0)

    def test_cart_below_threshold_pays_shipping(self):
        # 4 mugs (4800) are below the threshold.
        self.assertEqual(checkout([("mug", 4)])["shipping"], 495)


if __name__ == "__main__":
    unittest.main()
