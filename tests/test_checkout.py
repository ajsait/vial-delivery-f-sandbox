import unittest
from unittest import mock

from shop.checkout import PRICES, checkout


class CheckoutTest(unittest.TestCase):
    def test_small_cart_pays_shipping(self):
        self.assertEqual(checkout([("mug", 1)])["total"], 1695)

    def test_large_cart_ships_free(self):
        self.assertEqual(checkout([("tee", 3)])["shipping"], 0)


class BundleDiscountTest(unittest.TestCase):
    def test_mug_and_tee_get_discount(self):
        self.assertEqual(
            checkout([("mug", 1), ("tee", 1)]),
            {"items": 3700, "shipping": 495, "discount": 300, "total": 3895},
        )

    def test_discount_applies_once_per_cart(self):
        result = checkout([("mug", 2), ("tee", 2)])
        self.assertEqual(result["discount"], 300)
        self.assertEqual(result["items"], 7400)
        self.assertEqual(result["total"], 7400 + 0 - 300)

    def test_shipping_decided_on_items_before_discount(self):
        # No real bundle cart has items in 5001..5300, so set the poster
        # price to make items 5100: free shipping, though items - discount
        # (4800) is below the threshold.
        with mock.patch.dict(PRICES, {"poster": 1400}):
            result = checkout([("mug", 1), ("tee", 1), ("poster", 1)])
        self.assertEqual(
            result,
            {"items": 5100, "shipping": 0, "discount": 300, "total": 4800},
        )

    def test_bundle_cart_below_threshold_pays_shipping(self):
        result = checkout([("tee", 1), ("mug", 1), ("poster", 1)])
        self.assertEqual(
            result,
            {"items": 4700, "shipping": 495, "discount": 300, "total": 4895},
        )

    def test_cart_may_be_a_one_shot_iterator(self):
        self.assertEqual(
            checkout(iter([("mug", 1), ("tee", 1)])),
            {"items": 3700, "shipping": 495, "discount": 300, "total": 3895},
        )

    def test_zero_quantity_line_does_not_count(self):
        result = checkout([("mug", 0), ("tee", 1)])
        self.assertEqual(result["discount"], 0)
        self.assertEqual(result["total"], 2500 + 495)
        self.assertEqual(checkout([("mug", 1), ("tee", 0)])["discount"], 0)

    def test_carts_without_bundle_unchanged(self):
        cases = {
            (("mug", 1),): (1200, 495),
            (("tee", 3),): (7500, 0),
            (("poster", 2),): (2000, 495),
            (): (0, 495),
        }
        for cart, (items, shipping) in cases.items():
            with self.subTest(cart=cart):
                self.assertEqual(
                    checkout(list(cart)),
                    {
                        "items": items,
                        "shipping": shipping,
                        "discount": 0,
                        "total": items + shipping,
                    },
                )


if __name__ == "__main__":
    unittest.main()
