import unittest
from unittest import mock

from shop.checkout import checkout


class CheckoutTest(unittest.TestCase):
    def test_small_cart_pays_shipping(self):
        self.assertEqual(checkout([("mug", 1)])["total"], 1695)

    def test_large_cart_ships_free(self):
        self.assertEqual(checkout([("tee", 3)])["shipping"], 0)


class MemberTest(unittest.TestCase):
    def test_member_discount(self):
        self.assertEqual(checkout([("tee", 3)], member=True)["discount"], 1125)
        self.assertEqual(checkout([("tee", 3)], member=True)["total"], 6375)
        self.assertEqual(checkout([("tee", 3)])["discount"], 0)

    def test_discount_applies_at_threshold(self):
        r = checkout([("poster", 2)], member=True)
        self.assertEqual(r["discount"], 300)
        self.assertEqual(r["total"], 2195)

    def test_no_discount_below_threshold(self):
        r = checkout([("mug", 1)], member=True)
        self.assertEqual(r["discount"], 0)
        self.assertEqual(r["total"], 1695)

    def test_discount_rounds_down(self):
        with mock.patch.dict("shop.checkout.PRICES", {"odd": 2001, "odder": 2004}):
            self.assertEqual(checkout([("odd", 1)], member=True)["discount"], 300)
            self.assertEqual(checkout([("odder", 1)], member=True)["discount"], 300)


if __name__ == "__main__":
    unittest.main()
