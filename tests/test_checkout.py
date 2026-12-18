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
        result = checkout([("mug", 3), ("tee", 2), ("poster", 1)])
        self.assertEqual(result["discount"], 300)
        self.assertEqual(result["total"], result["items"] + result["shipping"] - 300)

    def test_bundle_cart_over_threshold_ships_free(self):
        self.assertEqual(
            checkout([("mug", 1), ("tee", 2)]),
            {"items": 6200, "shipping": 0, "discount": 300, "total": 5900},
        )

    def test_shipping_decided_on_items_before_discount(self):
        # No mug + tee cart at today's prices has items in (5000, 5300], so raise the
        # poster price to reach items 5100, which is 4800 after the discount.
        with mock.patch.dict(PRICES, {"poster": 1400}):
            result = checkout([("mug", 1), ("tee", 1), ("poster", 1)])
        self.assertEqual(
            result, {"items": 5100, "shipping": 0, "discount": 300, "total": 4800}
        )

    def test_cart_may_be_a_one_shot_iterator(self):
        self.assertEqual(checkout(iter([("mug", 1), ("tee", 1)]))["total"], 3895)

    def test_carts_without_bundle_have_zero_discount(self):
        cases = {
            (("mug", 2),): {"items": 2400, "shipping": 495, "total": 2895},
            (("tee", 3),): {"items": 7500, "shipping": 0, "total": 7500},
            (("mug", 1), ("tee", 0)): {"items": 1200, "shipping": 495, "total": 1695},
            (("mug", 0), ("tee", 1)): {"items": 2500, "shipping": 495, "total": 2995},
            (("poster", 1),): {"items": 1000, "shipping": 495, "total": 1495},
            (): {"items": 0, "shipping": 495, "total": 495},
        }
        for cart, expected in cases.items():
            with self.subTest(cart=cart):
                self.assertEqual(checkout(list(cart)), dict(expected, discount=0))


if __name__ == "__main__":
    unittest.main()
