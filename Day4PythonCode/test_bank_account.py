import unittest
from bank_account import BankAccount

class TestBankAccount(unittest.TestCase):

    def setUp(self):
        # Runs before every test
        self.account = BankAccount("Alice", 1000)

    def test_deposit_valid_amount(self):
        result = self.account.deposit(500)
        self.assertTrue(result)
        self.assertEqual(self.account.balance, 1500)

    def test_withdraw_valid_amount(self):
        result = self.account.withdraw(300)
        self.assertTrue(result)
        self.assertEqual(self.account.balance, 700)

    def test_withdraw_insufficient_balance(self):
        result = self.account.withdraw(2000)
        self.assertFalse(result)
        self.assertEqual(self.account.balance, 1000)

if __name__ == "__main__":
    unittest.main()
