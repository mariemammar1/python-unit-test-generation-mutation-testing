import pytest

from subject.bank_account import BankAccount

def test_BankAccount_init():
    account = BankAccount("John Doe", 100.0)
    assert account.owner == "John Doe"
    assert account.balance == 100.0

    with pytest.raises(ValueError):
        BankAccount("")
    with pytest.raises(ValueError):
        BankAccount("John Doe", -100.0)

def test_BankAccount_deposit():
    account = BankAccount("John Doe", 0.0)
    result = account.deposit(100.0)
    assert result == 100.0

    with pytest.raises(ValueError):
        account.deposit(-1.0)

def test_BankAccount_withdraw():
    account = BankAccount("John Doe", 100.0)
    result = account.withdraw(50.0)
    assert result == 50.0

    with pytest.raises(ValueError):
        account.withdraw(-1.0)
    with pytest.raises(ValueError):
        account.withdraw(100.1)

def test_BankAccount_transfer_to():
    account1 = BankAccount("John Doe", 100.0)
    account2 = BankAccount("Jane Doe", 0.0)
    result = account1.transfer_to(account2, 50.0)
    assert result == (50.0, 50.0)

    with pytest.raises(TypeError):
        account1.transfer_to("invalid", 50.0)