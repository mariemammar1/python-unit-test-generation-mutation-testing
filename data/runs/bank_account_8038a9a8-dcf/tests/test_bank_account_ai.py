import pytest
from datetime import date
from subject.bank_account import BankAccount

def test_BankAccount_init_valid():
    account = BankAccount("John Doe", 100.0)
    assert account.owner == "John Doe"
    assert account.balance == 100.0

def test_BankAccount_init_invalid_empty_owner():
    with pytest.raises(ValueError):
        BankAccount("", 100.0)

def test_BankAccount_init_invalid_negative_balance():
    with pytest.raises(ValueError):
        BankAccount("John Doe", -100.0)

def test_BankAccount_deposit_valid():
    account = BankAccount("John Doe", 100.0)
    new_balance = account.deposit(50.0)
    assert new_balance == 150.0

def test_BankAccount_deposit_invalid_nonpositive_amount():
    account = BankAccount("John Doe", 100.0)
    with pytest.raises(ValueError):
        account.deposit(0.0)

def test_BankAccount_withdraw_valid():
    account = BankAccount("John Doe", 100.0)
    new_balance = account.withdraw(50.0)
    assert new_balance == 50.0

def test_BankAccount_withdraw_invalid_nonpositive_amount():
    account = BankAccount("John Doe", 100.0)
    with pytest.raises(ValueError):
        account.withdraw(0.0)

def test_BankAccount_withdraw_invalid_insufficient_funds():
    account = BankAccount("John Doe", 100.0)
    with pytest.raises(ValueError):
        account.withdraw(150.0)

def test_BankAccount_transfer_to_valid():
    account1 = BankAccount("John Doe", 100.0)
    account2 = BankAccount("Jane Doe", 0.0)
    new_balance1, new_balance2 = account1.transfer_to(account2, 50.0)
    assert new_balance1 == 50.0
    assert new_balance2 == 50.0

def test_BankAccount_transfer_to_invalid_non_BankAccount_destination():
    account = BankAccount("John Doe", 100.0)
    with pytest.raises(TypeError):
        account.transfer_to("not a BankAccount", 50.0)