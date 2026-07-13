from models.expense import Expense
from models.database import Database
from models.bank_api import BankAPIClient

class ExpenseController:
    def __init__(self):
        self.db = Database()
        self.api_client = BankAPIClient(base_url="https://api.bank.com", api_key="your_api_key")

    def add_expense(self, date, description, amount, category):
        expense = Expense(date, description, amount, category)
        self.db.insert_expense(expense)

    def sync_with_bank(self):
        transactions = self.api_client.get_transactions()
        for transaction in transactions:
            self.add_expense(transaction["date"], transaction["description"], transaction["amount"], transaction["category"])