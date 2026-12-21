import unittest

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
        self.assertEqual(checkout([("mug", 3), ("tee", 2)])["discount"], 300)

    def test_carts_without_bundle_get_no_discount(self):
        cases = {
            "mug only": ([("mug", 2)], 2400, 495),
            "tee only": ([("tee", 1)], 2500, 495),
            "mug and poster": ([("mug", 1), ("poster", 1)], 2200, 495),
            "tee quantity zero": ([("mug", 1), ("tee", 0)], 1200, 495),
            "mug quantity zero": ([("mug", 0), ("tee", 3)], 7500, 0),
        }
        for name, (cart, items, shipping) in cases.items():
            with self.subTest(name):
                self.assertEqual(
                    checkout(cart),
                    {"items": items, "shipping": shipping, "discount": 0,
                     "total": items + shipping},
                )

    def test_shipping_is_decided_on_items_before_discount(self):
        below = checkout([("mug", 2), ("tee", 1)])
        self.assertEqual((below["items"], below["shipping"], below["total"]), (4900, 495, 5095))
        above = checkout([("mug", 1), ("tee", 1), ("poster", 2)])
        self.assertEqual((above["items"], above["shipping"], above["total"]), (5700, 0, 5400))


if __name__ == "__main__":
    unittest.main()
