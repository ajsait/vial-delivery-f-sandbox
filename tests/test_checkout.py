import unittest
from unittest import mock

from shop.checkout import checkout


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
        result = checkout([("mug", 2), ("tee", 3), ("mug", 1)])
        self.assertEqual(result["discount"], 300)
        self.assertEqual(result["items"], 3600 + 7500)
        self.assertEqual(result["total"], result["items"] + result["shipping"] - 300)

    def test_free_shipping_decided_on_undiscounted_items(self):
        self.assertEqual(
            checkout([("mug", 1), ("tee", 2)]),
            {"items": 6200, "shipping": 0, "discount": 300, "total": 5900},
        )

    def test_shipping_threshold_ignores_discount(self):
        # Real prices never put a bundle cart within 300 cents above the
        # threshold, so move the threshold: items 3700 ships free, while
        # items - discount (3400) would not.
        with mock.patch("shop.checkout.FREE_SHIPPING_FROM", 3500):
            result = checkout([("mug", 1), ("tee", 1)])
        self.assertEqual(result["shipping"], 0)
        self.assertEqual(result["total"], 3400)

    def test_bundle_discount_applies_to_one_shot_iterator(self):
        carts = {
            "iterator cart": iter([("mug", 1), ("tee", 1)]),
            "iterator entries": [iter(("mug", 1)), iter(("tee", 1))],
        }
        for name, cart in carts.items():
            with self.subTest(name):
                result = checkout(cart)
                self.assertEqual(result["discount"], 300)
                self.assertEqual(result["total"], 3895)

    def test_carts_without_bundle_have_zero_discount(self):
        carts = {
            "mug only": ([("mug", 1)], 1200, 495),
            "tee only": ([("tee", 3)], 7500, 0),
            "poster and mug": ([("poster", 1), ("mug", 1)], 2200, 495),
            "zero-quantity tee": ([("mug", 1), ("tee", 0)], 1200, 495),
            "empty": ([], 0, 495),
        }
        for name, (cart, items, shipping) in carts.items():
            with self.subTest(name):
                self.assertEqual(
                    checkout(cart),
                    {"items": items, "shipping": shipping, "discount": 0,
                     "total": items + shipping},
                )


if __name__ == "__main__":
    unittest.main()
