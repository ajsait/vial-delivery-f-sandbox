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

    def test_bundle_in_one_shot_iterable_cart(self):
        self.assertEqual(checkout(iter([("mug", 1), ("tee", 1)]))["total"], 3895)

    def test_discount_applies_once_per_cart(self):
        result = checkout([("mug", 3), ("tee", 2)])
        self.assertEqual(result["discount"], 300)
        self.assertEqual(result["total"], result["items"] + result["shipping"] - 300)

    def test_items_is_pre_discount_and_large_bundle_ships_free(self):
        self.assertEqual(
            checkout([("mug", 1), ("tee", 2)]),
            {"items": 6200, "shipping": 0, "discount": 300, "total": 5900},
        )

    def test_shipping_decided_on_items_before_discount(self):
        # items 5100 is over the free-shipping threshold; items - discount is not.
        with mock.patch.dict("shop.checkout.PRICES", {"mug": 2600, "tee": 2500}):
            self.assertEqual(
                checkout([("mug", 1), ("tee", 1)]),
                {"items": 5100, "shipping": 0, "discount": 300, "total": 4800},
            )

    def test_zero_quantity_does_not_count_toward_bundle(self):
        self.assertEqual(checkout([("mug", 1), ("tee", 0)])["discount"], 0)
        self.assertEqual(checkout([("mug", 0), ("tee", 1)])["discount"], 0)

    def test_carts_without_bundle_are_unchanged(self):
        cases = {
            (("mug", 1),): {"items": 1200, "shipping": 495, "discount": 0, "total": 1695},
            (("tee", 3),): {"items": 7500, "shipping": 0, "discount": 0, "total": 7500},
            (("poster", 1), ("mug", 2)): {"items": 3400, "shipping": 495, "discount": 0, "total": 3895},
        }
        for cart, expected in cases.items():
            with self.subTest(cart=cart):
                self.assertEqual(checkout(list(cart)), expected)


if __name__ == "__main__":
    unittest.main()
