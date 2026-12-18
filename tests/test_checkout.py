import unittest
from unittest import mock

from shop import checkout as checkout_module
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
        result = checkout([("mug", 2), ("tee", 3)])
        self.assertEqual(result["discount"], 300)
        self.assertEqual(result["total"], 2400 + 7500 + 0 - 300)

    def test_bundle_detected_when_cart_is_an_iterator(self):
        result = checkout(iter([("mug", 1), ("tee", 1)]))
        self.assertEqual((result["discount"], result["total"]), (300, 3895))

    def test_shipping_decided_on_items_before_discount(self):
        # items 5100 ships free even though items - discount is 4800.
        with mock.patch.dict(checkout_module.PRICES, {"mug": 2600, "tee": 2500}):
            self.assertEqual(
                checkout([("mug", 1), ("tee", 1)]),
                {"items": 5100, "shipping": 0, "discount": 300, "total": 4800},
            )

    def test_carts_without_bundle_get_no_discount(self):
        cases = {
            "mug only": ([("mug", 1)], 1200, 495),
            "tee only": ([("tee", 1), ("poster", 1)], 3500, 495),
            "zero-quantity tee": ([("mug", 1), ("tee", 0)], 1200, 495),
            "zero-quantity mug": ([("mug", 0), ("tee", 3)], 7500, 0),
        }
        for name, (cart, items, shipping) in cases.items():
            with self.subTest(name):
                self.assertEqual(
                    checkout(cart),
                    {"items": items, "shipping": shipping, "discount": 0,
                     "total": items + shipping},
                )


if __name__ == "__main__":
    unittest.main()
