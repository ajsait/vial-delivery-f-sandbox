import unittest
from unittest import mock

from shop.checkout import checkout


class CheckoutTest(unittest.TestCase):
    def test_small_cart_pays_shipping(self):
        self.assertEqual(checkout([("mug", 1)])["total"], 1695)

    def test_large_cart_ships_free(self):
        self.assertEqual(checkout([("tee", 3)])["shipping"], 0)


class BundleDiscountTest(unittest.TestCase):
    def test_mug_and_tee_get_300_off(self):
        self.assertEqual(
            checkout([("mug", 1), ("tee", 1)]),
            {"items": 3700, "shipping": 495, "discount": 300, "total": 3895},
        )

    def test_discount_applies_once_per_cart(self):
        result = checkout([("mug", 3), ("tee", 2), ("mug", 1)])
        self.assertEqual(result["discount"], 300)
        self.assertEqual(result["total"], result["items"] + result["shipping"] - 300)

    def test_bundle_detected_for_one_shot_iterable(self):
        result = checkout(iter([("mug", 1), ("tee", 1)]))
        self.assertEqual(result["discount"], 300)
        self.assertEqual(result["total"], 3895)

    def test_shipping_decided_on_items_before_discount(self):
        # items 5100 is above the free-shipping threshold; items - discount is not.
        with mock.patch.dict("shop.checkout.PRICES", {"mug": 2600, "tee": 2500}):
            result = checkout([("mug", 1), ("tee", 1)])
        self.assertEqual(
            result, {"items": 5100, "shipping": 0, "discount": 300, "total": 4800}
        )

    def test_no_bundle_without_both_items(self):
        for cart in (
            [("mug", 2)],
            [("tee", 1), ("poster", 1)],
            [("mug", 1), ("tee", 0)],
            [("mug", 0), ("tee", 1)],
            [],
        ):
            with self.subTest(cart=cart):
                self.assertEqual(checkout(cart)["discount"], 0)

    def test_non_bundle_cart_otherwise_unchanged(self):
        self.assertEqual(
            checkout([("poster", 2)]),
            {"items": 2000, "shipping": 495, "discount": 0, "total": 2495},
        )
        self.assertEqual(
            checkout([("tee", 3)]),
            {"items": 7500, "shipping": 0, "discount": 0, "total": 7500},
        )


if __name__ == "__main__":
    unittest.main()
