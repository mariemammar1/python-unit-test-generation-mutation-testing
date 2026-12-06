import pytest

from subject.bank_account import BankAccount

def test_init():
    account = BankAccount("John Doe", 1000)
    assert account.owner == "John Doe"
    assert account.balance == 1000.0

    with pytest.raises(ValueError):
        BankAccount("", 1000)

    with pytest.raises(ValueError):
        BankAccount("John Doe", -1000)

def test_deposit():
    account = BankAccount("John Doe", 1000)
    assert account.deposit(100) == 1100.0

    with pytest.raises(ValueError):
        account.deposit(0)

    with pytest.raises(ValueError):
        account.deposit(-100)

def test_withdraw():
    account = BankAccount("John Doe", 1000)
    assert account.withdraw(100) == 900.0

    with pytest.raises(ValueError):
        account.withdraw(0)

    with pytest.raises(ValueError):
        account.withdraw(-100)

    with pytest.raises(ValueError):
        account.withdraw(1001)

def test_transfer_to():
    account1 = BankAccount("John Doe", 1000)
    account2 = BankAccount("Jane Doe", 0)
    assert account1.transfer_to(account2, 500) == (500.0, 500.0)

    with pytest.raises(TypeError):
        account1.transfer_to(123, 500)

    account1 = BankAccount("John Doe", 1000)
    account2 = BankAccount("Jane Doe", 0)
    assert account1.transfer_to(account2, 1000) == (0.0, 1000.0)