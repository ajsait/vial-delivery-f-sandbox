import unittest
from unittest import mock

from shop.checkout import PRICES, checkout


class CheckoutTest(unittest.TestCase):
    def test_small_cart_pays_shipping(self):
        self.assertEqual(checkout([("mug", 1)])["total"], 1695)

    def test_large_cart_ships_free(self):
        self.assertEqual(checkout([("tee", 3)])["shipping"], 0)


class BundleDiscountTest(unittest.TestCase):
    def test_mug_and_tee_get_bundle_discount(self):
        self.assertEqual(
            checkout([("mug", 1), ("tee", 1)]),
            {"items": 3700, "shipping": 495, "discount": 300, "total": 3895},
        )

    def test_discount_applies_once_per_cart(self):
        result = checkout([("mug", 2), ("tee", 3), ("poster", 1)])
        self.assertEqual(result["discount"], 300)
        self.assertEqual(result["items"], 10900)
        self.assertEqual(result["total"], 10900 + 0 - 300)

    def test_bundle_across_repeated_lines(self):
        result = checkout([("tee", 1), ("poster", 1), ("tee", 1), ("mug", 1)])
        self.assertEqual(result["discount"], 300)
        self.assertEqual(result["total"], 7200 + 0 - 300)

    def test_bundle_from_one_shot_iterator(self):
        cart = iter([("mug", 1), ("tee", 1)])
        self.assertEqual(
            checkout(cart),
            {"items": 3700, "shipping": 495, "discount": 300, "total": 3895},
        )

    def test_no_discount_without_both_items(self):
        for cart in ([("mug", 3)], [("tee", 1)], [("poster", 2)], []):
            with self.subTest(cart=cart):
                self.assertEqual(checkout(cart)["discount"], 0)

    def test_zero_quantity_does_not_count_toward_bundle(self):
        for cart in ([("mug", 0), ("tee", 1)], [("mug", 1), ("tee", 0)]):
            with self.subTest(cart=cart):
                self.assertEqual(checkout(cart)["discount"], 0)

    def test_non_bundle_cart_otherwise_unchanged(self):
        self.assertEqual(
            checkout([("mug", 1), ("poster", 1)]),
            {"items": 2200, "shipping": 495, "discount": 0, "total": 2695},
        )
        self.assertEqual(
            checkout([("tee", 3)]),
            {"items": 7500, "shipping": 0, "discount": 0, "total": 7500},
        )

    def test_shipping_decided_on_items_before_discount(self):
        # items 5100 > 5000 ships free even though items - discount is 4800.
        with mock.patch.dict(PRICES, {"mug": 2600, "tee": 2500}):
            self.assertEqual(
                checkout([("mug", 1), ("tee", 1)]),
                {"items": 5100, "shipping": 0, "discount": 300, "total": 4800},
            )


if __name__ == "__main__":
    unittest.main()
