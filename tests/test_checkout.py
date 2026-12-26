import unittest
from unittest import mock

from shop.checkout import PRICES, checkout


class CheckoutTest(unittest.TestCase):
    def test_small_cart_pays_shipping(self):
        self.assertEqual(checkout([("mug", 1)])["total"], 1695)

    def test_large_cart_ships_free(self):
        self.assertEqual(checkout([("tee", 3)])["shipping"], 0)


if __name__ == "__main__":
    unittest.main()


class MemberTest(unittest.TestCase):
    def test_member_discount(self):
        self.assertEqual(checkout([("tee", 3)], member=True)["discount"], 1125)
        self.assertEqual(checkout([("tee", 3)], member=True)["total"], 6375)
        self.assertEqual(checkout([("tee", 3)])["discount"], 0)

    def test_member_discount_starts_at_2000_cents(self):
        priced = checkout([("poster", 2)], member=True)
        self.assertEqual(priced["discount"], 300)
        self.assertEqual(priced["total"], 2195)

    def test_member_pays_full_price_below_2000_cents(self):
        self.assertEqual(checkout([("mug", 1)], member=True), checkout([("mug", 1)]))
        with mock.patch.dict(PRICES, {"sticker": 1999}):
            self.assertEqual(checkout([("sticker", 1)], member=True)["discount"], 0)

    def test_member_discount_rounds_down(self):
        with mock.patch.dict(PRICES, {"sticker": 2005}):
            self.assertEqual(checkout([("sticker", 1)], member=True)["discount"], 300)
