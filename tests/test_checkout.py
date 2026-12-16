import unittest

from shop.checkout import PRICES, checkout


class CheckoutTest(unittest.TestCase):
    def test_catalogue_unit_prices_are_capped(self):
        for sku, price in PRICES.items():
            with self.subTest(sku=sku):
                self.assertLessEqual(price, 1800)

    def test_checkout_prices_tee_at_catalogue_cap(self):
        self.assertEqual(checkout([("tee", 1)])["items"], 1800)

    def test_small_cart_pays_shipping(self):
        self.assertEqual(checkout([("mug", 1)])["total"], 1695)

    def test_large_cart_ships_free(self):
        self.assertEqual(checkout([("tee", 3)])["shipping"], 0)


if __name__ == "__main__":
    unittest.main()
