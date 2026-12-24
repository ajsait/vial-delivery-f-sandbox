import unittest

from shop.checkout import checkout


class CheckoutTest(unittest.TestCase):
    def test_small_cart_pays_shipping(self):
        self.assertEqual(checkout([("mug", 1)])["total"], 1695)

    def test_large_cart_ships_free(self):
        self.assertEqual(checkout([("tee", 3)])["shipping"], 0)

    def test_non_member_result_unchanged(self):
        expected = {"items": 1200, "shipping": 495, "total": 1695}
        self.assertEqual(checkout([("mug", 1)]), expected)
        self.assertEqual(checkout([("mug", 1)], member=False), expected)


class MemberTest(unittest.TestCase):
    def test_member_discount_on_free_shipping_cart(self):
        result = checkout([("tee", 3)], member=True)
        self.assertEqual(result["discount"], 750)
        self.assertEqual(result["total"], 6750)

    def test_member_discount_excludes_shipping(self):
        self.assertEqual(
            checkout([("mug", 1)], member=True),
            {"items": 1200, "shipping": 495, "discount": 120, "total": 1575},
        )


if __name__ == "__main__":
    unittest.main()
