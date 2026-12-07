"""Bank account operations with validation and boundary cases."""

class BankAccount:
    def __init__(self, owner, balance=0):
        if not owner or not owner.strip():
            raise ValueError("owner is required")
        if balance < 0:
            raise ValueError("initial balance cannot be negative")
        self.owner = owner.strip()
        self.balance = float(balance)

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("deposit must be positive")
        self.balance += amount
        return self.balance

    def withdraw(self, amount):
        if amount <= 0:
            raise ValueError("withdrawal must be positive")
        if amount > self.balance:
            raise ValueError("insufficient funds")
        self.balance -= amount
        return self.balance

    def transfer_to(self, other, amount):
        if not isinstance(other, BankAccount):
            raise TypeError("destination must be a BankAccount")
        self.withdraw(amount)
        other.deposit(amount)
        return self.balance, other.balance
