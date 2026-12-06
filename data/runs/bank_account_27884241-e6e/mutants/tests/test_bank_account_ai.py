import pytest

from subject.bank_account import BankAccount

def test_init_valid():
    account = BankAccount("John Doe", 100.0)
    assert account.owner == "John Doe"
    assert account.balance == 100.0

def test_init_invalid_empty_owner():
    with pytest.raises(ValueError):
        BankAccount("", 100.0)

def test_init_invalid_negative_balance():
    with pytest.raises(ValueError):
        BankAccount("John Doe", -100.0)

def test_deposit_valid():
    account = BankAccount("John Doe", 100.0)
    assert account.deposit(50.0) == 150.0

def test_deposit_invalid_non_positive_amount():
    account = BankAccount("John Doe", 100.0)
    with pytest.raises(ValueError):
        account.deposit(-50.0)

def test_withdraw_valid():
    account = BankAccount("John Doe", 100.0)
    assert account.withdraw(50.0) == 50.0

def test_withdraw_invalid_non_positive_amount():
    account = BankAccount("John Doe", 100.0)
    with pytest.raises(ValueError):
        account.withdraw(-50.0)

def test_withdraw_insufficient_funds():
    account = BankAccount("John Doe", 100.0)
    with pytest.raises(ValueError):
        account.withdraw(150.0)

def test_transfer_to_valid():
    account1 = BankAccount("John Doe", 100.0)
    account2 = BankAccount("Jane Doe", 0.0)
    account1_balance, account2_balance = account1.transfer_to(account2, 50.0)
    assert account1.balance == 50.0
    assert account2.balance == 50.0

def test_transfer_to_invalid_non_bank_account_destination():
    account = BankAccount("John Doe", 100.0)
    with pytest.raises(TypeError):
        account.transfer_to("invalid_destination", 50.0)