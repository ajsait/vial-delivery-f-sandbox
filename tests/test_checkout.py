import unittest
from unittest.mock import patch

from shop.checkout import PRICES, checkout


class CheckoutTest(unittest.TestCase):
    def test_small_cart_pays_shipping(self):
        self.assertEqual(checkout([("mug", 1)])["total"], 1695)

    def test_large_cart_ships_free(self):
        self.assertEqual(checkout([("tee", 3)])["shipping"], 0)

    def test_bundle_takes_300_off_total_only(self):
        self.assertEqual(
            checkout([("mug", 1), ("tee", 1)]),
            {"items": 3700, "shipping": 495, "discount": 300, "total": 3895},
        )

    def test_bundle_discount_applies_once_per_cart(self):
        self.assertEqual(
            checkout([("mug", 2), ("tee", 2), ("mug", 1)]),
            {"items": 8600, "shipping": 0, "discount": 300, "total": 8300},
        )

    def test_bundle_is_found_in_a_one_shot_iterator(self):
        self.assertEqual(
            checkout(iter([("mug", 1), ("tee", 1)])),
            {"items": 3700, "shipping": 495, "discount": 300, "total": 3895},
        )

    def test_shipping_is_decided_before_the_discount(self):
        # No cart at the real prices lands in this window, so change one price:
        # 5100 before the discount, 4800 after it.
        with patch.dict(PRICES, {"poster": 1400}):
            result = checkout([("mug", 1), ("tee", 1), ("poster", 1)])
        self.assertEqual(
            result,
            {"items": 5100, "shipping": 0, "discount": 300, "total": 4800},
        )

    def test_carts_without_the_bundle_are_unchanged(self):
        cases = [
            ([], 0, 495),
            ([("mug", 2)], 2400, 495),
            ([("tee", 1), ("poster", 1)], 3500, 495),
            ([("tee", 3)], 7500, 0),
            ([("mug", 0), ("tee", 1)], 2500, 495),
            ([("mug", 1), ("tee", 0)], 1200, 495),
        ]
        for cart, items, shipping in cases:
            with self.subTest(cart=cart):
                self.assertEqual(
                    checkout(cart),
                    {
                        "items": items,
                        "shipping": shipping,
                        "discount": 0,
                        "total": items + shipping,
                    },
                )


if __name__ == "__main__":
    unittest.main()
