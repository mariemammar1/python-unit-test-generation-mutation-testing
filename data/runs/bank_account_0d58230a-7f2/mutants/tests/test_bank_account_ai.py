import pytest
from datetime import date
from subject.bank_account import BankAccount

def test_bank_account_init():
    account = BankAccount("John Doe", 1000.0)
    assert account.owner == "John Doe"
    assert account.balance == 1000.0

def test_bank_account_init_invalid_owner():
    with pytest.raises(ValueError):
        BankAccount("", 1000.0)

def test_bank_account_init_invalid_balance():
    with pytest.raises(ValueError):
        BankAccount("John Doe", -1000.0)

def test_bank_account_deposit():
    account = BankAccount("John Doe", 1000.0)
    assert account.deposit(500.0) == 1500.0

def test_bank_account_deposit_zero():
    account = BankAccount("John Doe", 1000.0)
    with pytest.raises(ValueError):
        account.deposit(0.0)

def test_bank_account_withdraw():
    account = BankAccount("John Doe", 1000.0)
    assert account.withdraw(500.0) == 500.0

def test_bank_account_withdraw_zero():
    account = BankAccount("John Doe", 1000.0)
    with pytest.raises(ValueError):
        account.withdraw(0.0)

def test_bank_account_withdraw_insufficient_funds():
    account = BankAccount("John Doe", 1000.0)
    with pytest.raises(ValueError):
        account.withdraw(2000.0)

def test_bank_account_transfer_to():
    account1 = BankAccount("John Doe", 1000.0)
    account2 = BankAccount("Jane Doe", 0.0)
    assert account1.transfer_to(account2, 500.0) == (500.0, 500.0)

def test_bank_account_transfer_to_invalid_destination():
    account = BankAccount("John Doe", 1000.0)
    with pytest.raises(TypeError):
        account.transfer_to("not a BankAccount", 500.0)

def test_bank_account_transfer_to_insufficient_funds():
    account1 = BankAccount("John Doe", 1000.0)
    account2 = BankAccount("Jane Doe", 0.0)
    with pytest.raises(ValueError):
        account1.transfer_to(account2, 2000.0)