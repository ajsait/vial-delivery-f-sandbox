import unittest

from shop.checkout import checkout


class CheckoutTest(unittest.TestCase):
    def test_small_cart_pays_shipping(self):
        self.assertEqual(checkout([("mug", 1)])["total"], 1695)

    def test_large_cart_ships_free(self):
        self.assertEqual(checkout([("tee", 3)])["shipping"], 0)


class MemberTest(unittest.TestCase):
    def assertCents(self, value, expected):
        self.assertIs(type(value), int)
        self.assertEqual(value, expected)

    def test_member_discount_excludes_shipping(self):
        r = checkout([("mug", 1)], member=True)
        self.assertCents(r["discount"], 120)
        self.assertCents(r["total"], 1575)

    def test_member_discount_with_free_shipping(self):
        r = checkout([("tee", 3)], member=True)  # 7500 items, ships free
        self.assertCents(r["discount"], 750)
        self.assertCents(r["total"], 6750)

    def test_non_member_has_no_discount(self):
        r = checkout([("mug", 1)])
        self.assertCents(r["discount"], 0)
        self.assertCents(r["total"], 1695)


if __name__ == "__main__":
    unittest.main()
