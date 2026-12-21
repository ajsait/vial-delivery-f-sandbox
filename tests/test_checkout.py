import unittest
from unittest import mock

from shop.checkout import PRICES, checkout


class CheckoutTest(unittest.TestCase):
    def test_small_cart_pays_shipping(self):
        self.assertEqual(checkout([("mug", 1)])["total"], 1695)

    def test_large_cart_ships_free(self):
        self.assertEqual(checkout([("tee", 3)])["shipping"], 0)

    def test_mug_and_tee_get_bundle_discount(self):
        self.assertEqual(
            checkout([("mug", 1), ("tee", 1)]),
            {"items": 3700, "shipping": 495, "discount": 300, "total": 3895},
        )

    def test_bundle_discount_applies_once_per_cart(self):
        self.assertEqual(checkout([("mug", 3), ("tee", 2)])["discount"], 300)

    def test_carts_without_bundle_get_no_discount(self):
        cases = {
            "mug only": ([("mug", 2)], 2400, 495),
            "tee only": ([("tee", 1)], 2500, 495),
            "mug and poster": ([("mug", 1), ("poster", 1)], 2200, 495),
            "tee quantity zero": ([("mug", 1), ("tee", 0)], 1200, 495),
            "mug quantity zero": ([("mug", 0), ("tee", 3)], 7500, 0),
        }
        for name, (cart, items, shipping) in cases.items():
            with self.subTest(name):
                self.assertEqual(
                    checkout(cart),
                    {"items": items, "shipping": shipping, "discount": 0,
                     "total": items + shipping},
                )

    def test_shipping_is_decided_on_items_before_discount(self):
        below = checkout([("mug", 2), ("tee", 1)])
        self.assertEqual((below["items"], below["shipping"], below["total"]), (4900, 495, 5095))
        above = checkout([("mug", 1), ("tee", 1), ("poster", 2)])
        self.assertEqual((above["items"], above["shipping"], above["total"]), (5700, 0, 5400))

    def test_discount_does_not_affect_free_shipping_threshold(self):
        # Current prices give no bundle cart with items in (5000, 5300],
        # so make one: 1200 + 2500 + 1500 = 5200 ships free despite the discount.
        with mock.patch.dict(PRICES, {"poster": 1500}):
            result = checkout([("mug", 1), ("tee", 1), ("poster", 1)])
        self.assertEqual(
            result, {"items": 5200, "shipping": 0, "discount": 300, "total": 4900}
        )

    def test_cart_may_be_a_one_shot_iterable(self):
        self.assertEqual(checkout(iter([("mug", 1), ("tee", 1)]))["discount"], 300)


if __name__ == "__main__":
    unittest.main()
