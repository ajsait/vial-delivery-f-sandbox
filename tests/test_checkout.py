import unittest
from unittest import mock

from shop.checkout import checkout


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
        self.assertEqual(checkout([("mug", 3), ("tee", 2)])["discount"], 300)

    def test_carts_without_bundle_are_unchanged(self):
        self.assertEqual(
            checkout([("mug", 1)]),
            {"items": 1200, "shipping": 495, "discount": 0, "total": 1695},
        )
        self.assertEqual(
            checkout([("tee", 3)]),
            {"items": 7500, "shipping": 0, "discount": 0, "total": 7500},
        )

    def test_zero_quantity_line_does_not_trigger_bundle(self):
        self.assertEqual(checkout([("mug", 1), ("tee", 0)])["discount"], 0)

    def test_free_shipping_decided_before_discount(self):
        self.assertEqual(
            checkout([("mug", 1), ("tee", 1), ("poster", 2)]),
            {"items": 5700, "shipping": 0, "discount": 300, "total": 5400},
        )

    def test_shipping_charged_on_items_below_threshold(self):
        self.assertEqual(
            checkout([("mug", 2), ("tee", 1)]),
            {"items": 4900, "shipping": 495, "discount": 300, "total": 5095},
        )

    def test_shipping_threshold_compares_pre_discount_items(self):
        # 5700 is above a 5500 threshold, 5400 (after discount) is not.
        with mock.patch("shop.checkout.FREE_SHIPPING_FROM", 5500):
            result = checkout([("mug", 1), ("tee", 1), ("poster", 2)])
        self.assertEqual(result["shipping"], 0)
        self.assertEqual(result["total"], 5400)

    def test_accepts_single_pass_iterable(self):
        result = checkout(iter([("mug", 1), ("tee", 1)]))
        self.assertEqual(result["discount"], 300)
        self.assertEqual(result["total"], 3895)


if __name__ == "__main__":
    unittest.main()
