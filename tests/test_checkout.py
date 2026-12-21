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
    def test_mug_and_tee_get_bundle_discount(self):
        self.assertEqual(
            checkout([("mug", 1), ("tee", 1)]),
            {"items": 3700, "shipping": 495, "discount": 300, "total": 3895},
        )

    def test_discount_applies_once_per_cart(self):
        result = checkout([("mug", 3), ("tee", 2)])
        self.assertEqual(result["discount"], 300)
        self.assertEqual(result["items"], 8600)
        self.assertEqual(
            result["total"], result["items"] + result["shipping"] - 300
        )

    def test_discount_applies_once_with_repeated_lines(self):
        result = checkout([("mug", 1), ("tee", 1), ("mug", 1), ("tee", 1)])
        self.assertEqual(result["discount"], 300)

    def test_bundle_discount_with_iterator_cart(self):
        self.assertEqual(
            checkout(iter([("mug", 1), ("tee", 1)])),
            {"items": 3700, "shipping": 495, "discount": 300, "total": 3895},
        )

    def test_generator_reusing_a_mutable_row_is_priced_per_yield(self):
        def rows():
            row = ["mug", 1]
            yield row
            row[0] = "poster"
            yield row

        self.assertEqual(
            checkout(rows()),
            {"items": 2200, "shipping": 495, "discount": 0, "total": 2695},
        )

    def test_shipping_decided_on_items_before_discount(self):
        with mock.patch.dict(checkout_module.PRICES, {"mug": 2600}):
            result = checkout([("mug", 1), ("tee", 1)])
        self.assertEqual(
            result, {"items": 5100, "shipping": 0, "discount": 300, "total": 4800}
        )

    def test_large_bundle_ships_free(self):
        self.assertEqual(
            checkout([("mug", 1), ("tee", 2)]),
            {"items": 6200, "shipping": 0, "discount": 300, "total": 5900},
        )

    def test_carts_without_bundle_are_unchanged(self):
        cases = {
            "mug only": ([("mug", 2)], 2400, 495),
            "tee only": ([("tee", 1)], 2500, 495),
            "mug and poster": ([("mug", 1), ("poster", 1)], 2200, 495),
            "tee with zero mugs": ([("mug", 0), ("tee", 1)], 2500, 495),
            "mug with zero tees": ([("mug", 1), ("tee", 0)], 1200, 495),
            "empty": ([], 0, 495),
        }
        for name, (cart, items, shipping) in cases.items():
            with self.subTest(name):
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
