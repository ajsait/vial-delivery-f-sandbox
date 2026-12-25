import unittest

from shop.checkout import checkout


class CheckoutTest(unittest.TestCase):
    def test_small_cart_pays_shipping(self):
        self.assertEqual(checkout([("mug", 1)])["total"], 1695)

    def test_large_cart_ships_free(self):
        self.assertEqual(checkout([("tee", 3)])["shipping"], 0)


class MemberTest(unittest.TestCase):
    def test_member_discount_excludes_shipping(self):
        r = checkout([("mug", 1)], member=True)
        self.assertEqual(r["discount"], 120)
        self.assertEqual(r["total"], 1575)

    def test_member_discount_keeps_free_shipping(self):
        r = checkout([("tee", 2), ("poster", 1)], member=True)
        self.assertEqual(r, {"items": 6000, "shipping": 0, "discount": 600, "total": 5400})

    def test_amounts_are_integer_cents(self):
        for cart in ([], [("mug", 1)], [("tee", 3)]):
            for member in (False, True):
                for name, amount in checkout(cart, member=member).items():
                    with self.subTest(cart=cart, member=member, amount=name):
                        self.assertIs(type(amount), int)


if __name__ == "__main__":
    unittest.main()
