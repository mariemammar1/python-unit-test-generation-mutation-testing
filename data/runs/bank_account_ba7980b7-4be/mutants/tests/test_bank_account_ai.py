import pytest
from subject.bank_account import BankAccount

def test_bank_account_init():
    account = BankAccount('John Doe', 1000.0)
    assert account.owner == 'John Doe'
    assert account.balance == 1000.0

def test_bank_account_init_invalid_owner():
    with pytest.raises(ValueError):
        BankAccount('', 1000.0)

def test_bank_account_init_negative_balance():
    with pytest.raises(ValueError):
        BankAccount('John Doe', -1000.0)

def test_deposit():
    account = BankAccount('John Doe', 1000.0)
    new_balance = account.deposit(500.0)
    assert new_balance == 1500.0

def test_deposit_negative_amount():
    account = BankAccount('John Doe', 1000.0)
    with pytest.raises(ValueError):
        account.deposit(-500.0)

def test_withdraw():
    account = BankAccount('John Doe', 1500.0)
    new_balance = account.withdraw(500.0)
    assert new_balance == 1000.0

def test_withdraw_negative_amount():
    account = BankAccount('John Doe', 1500.0)
    with pytest.raises(ValueError):
        account.withdraw(-500.0)

def test_withdraw_insufficient_funds():
    account = BankAccount('John Doe', 1000.0)
    with pytest.raises(ValueError):
        account.withdraw(2000.0)

def test_transfer_to():
    account1 = BankAccount('John Doe', 1500.0)
    account2 = BankAccount('Jane Doe', 1000.0)
    new_balance1, new_balance2 = account1.transfer_to(account2, 500.0)
    assert new_balance1 == 1000.0
    assert new_balance2 == 1500.0

def test_transfer_to_non_bank_account():
    account = BankAccount('John Doe', 1500.0)
    with pytest.raises(TypeError):
        account.transfer_to('not a bank account', 500.0)

def test_init_default_balance():
    account = BankAccount("John")
    assert account.balance == 0

def test_init_negative_balance():
    with pytest.raises(ValueError):
        BankAccount("John", -1)

def test_init_balance_zero():
    account = BankAccount("John", 0)
    assert account.balance == 0

def test_init_balance_positive():
    account = BankAccount("John", 1)
    assert account.balance == 1

def test_init_empty_owner():
    with pytest.raises(ValueError):
        BankAccount("")

def test_init_owner_whitespace():
    with pytest.raises(ValueError):
        BankAccount("   ")

def test_deposit_at_zero_balance():
    account = BankAccount("John")
    assert account.deposit(1) == 1

def test_withdraw_from_zero_balance():
    account = BankAccount("John")
    with pytest.raises(ValueError):
        account.withdraw(1)

def test_transfer_to_from_zero_balance():
    account1 = BankAccount("John")
    account2 = BankAccount("Alice")
    with pytest.raises(ValueError):
        account1.transfer_to(account2, 1)
