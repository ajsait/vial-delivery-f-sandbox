import unittest

from shop.checkout import checkout


class CheckoutTest(unittest.TestCase):
    def test_small_cart_pays_shipping(self):
        self.assertEqual(checkout([("mug", 1)])["total"], 1695)

    def test_large_cart_ships_free(self):
        self.assertEqual(checkout([("tee", 3)])["shipping"], 0)


if __name__ == "__main__":
    unittest.main()


class MemberTest(unittest.TestCase):
    def test_member_discount_excludes_shipping(self):
        r = checkout([("mug", 1)], member=True)
        self.assertEqual(r["discount"], 120)
        self.assertEqual(r["total"], 1575)

    def test_member_amounts_are_integer_cents(self):
        r = checkout([("mug", 1)], member=True)
        self.assertIs(type(r["discount"]), int)
        self.assertIs(type(r["total"]), int)

    def test_member_discount_with_free_shipping(self):
        # 3 tees + 1 mug = 8700 cents; free shipping; 10% = 870
        r = checkout([("tee", 3), ("mug", 1)], member=True)
        self.assertEqual((r["discount"], r["shipping"], r["total"]), (870, 0, 7830))

    def test_non_member_has_no_discount(self):
        r = checkout([("mug", 1)])
        self.assertEqual((r["discount"], r["total"]), (0, 1695))
