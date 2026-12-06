"""Bank account operations with validation and boundary cases."""
from mutmut.mutation.trampoline import wrap_in_trampoline as _mutmut_mutated, MutantDict


from mutmut.mutation.trampoline import get_class_attribute as _mutmut_get_class_attribute
mutants_xǁBankAccountǁ__init____mutmut: MutantDict = {}  # type: ignore # mutmut generated
mutants_xǁBankAccountǁdeposit__mutmut: MutantDict = {}  # type: ignore # mutmut generated
mutants_xǁBankAccountǁwithdraw__mutmut: MutantDict = {}  # type: ignore # mutmut generated
mutants_xǁBankAccountǁtransfer_to__mutmut: MutantDict = {}  # type: ignore # mutmut generated

class BankAccount:
    @_mutmut_mutated(mutants_xǁBankAccountǁ__init____mutmut)
    def __init__(self, owner, balance=0):
        if not owner or not owner.strip():
            raise ValueError("owner is required")
        if balance < 0:
            raise ValueError("initial balance cannot be negative")
        self.owner = owner.strip()
        self.balance = float(balance)
    def xǁBankAccountǁ__init____mutmut_orig(self, owner, balance=0):
        if not owner or not owner.strip():
            raise ValueError("owner is required")
        if balance < 0:
            raise ValueError("initial balance cannot be negative")
        self.owner = owner.strip()
        self.balance = float(balance)
    def xǁBankAccountǁ__init____mutmut_1(self, owner, balance=1):
        if not owner or not owner.strip():
            raise ValueError("owner is required")
        if balance < 0:
            raise ValueError("initial balance cannot be negative")
        self.owner = owner.strip()
        self.balance = float(balance)
    def xǁBankAccountǁ__init____mutmut_2(self, owner, balance=0):
        if not owner and not owner.strip():
            raise ValueError("owner is required")
        if balance < 0:
            raise ValueError("initial balance cannot be negative")
        self.owner = owner.strip()
        self.balance = float(balance)
    def xǁBankAccountǁ__init____mutmut_3(self, owner, balance=0):
        if owner or not owner.strip():
            raise ValueError("owner is required")
        if balance < 0:
            raise ValueError("initial balance cannot be negative")
        self.owner = owner.strip()
        self.balance = float(balance)
    def xǁBankAccountǁ__init____mutmut_4(self, owner, balance=0):
        if not owner or owner.strip():
            raise ValueError("owner is required")
        if balance < 0:
            raise ValueError("initial balance cannot be negative")
        self.owner = owner.strip()
        self.balance = float(balance)
    def xǁBankAccountǁ__init____mutmut_5(self, owner, balance=0):
        if not owner or not owner.strip():
            raise ValueError(None)
        if balance < 0:
            raise ValueError("initial balance cannot be negative")
        self.owner = owner.strip()
        self.balance = float(balance)
    def xǁBankAccountǁ__init____mutmut_6(self, owner, balance=0):
        if not owner or not owner.strip():
            raise ValueError("XXowner is requiredXX")
        if balance < 0:
            raise ValueError("initial balance cannot be negative")
        self.owner = owner.strip()
        self.balance = float(balance)
    def xǁBankAccountǁ__init____mutmut_7(self, owner, balance=0):
        if not owner or not owner.strip():
            raise ValueError("OWNER IS REQUIRED")
        if balance < 0:
            raise ValueError("initial balance cannot be negative")
        self.owner = owner.strip()
        self.balance = float(balance)
    def xǁBankAccountǁ__init____mutmut_8(self, owner, balance=0):
        if not owner or not owner.strip():
            raise ValueError("owner is required")
        if balance <= 0:
            raise ValueError("initial balance cannot be negative")
        self.owner = owner.strip()
        self.balance = float(balance)
    def xǁBankAccountǁ__init____mutmut_9(self, owner, balance=0):
        if not owner or not owner.strip():
            raise ValueError("owner is required")
        if balance < 1:
            raise ValueError("initial balance cannot be negative")
        self.owner = owner.strip()
        self.balance = float(balance)
    def xǁBankAccountǁ__init____mutmut_10(self, owner, balance=0):
        if not owner or not owner.strip():
            raise ValueError("owner is required")
        if balance < 0:
            raise ValueError(None)
        self.owner = owner.strip()
        self.balance = float(balance)
    def xǁBankAccountǁ__init____mutmut_11(self, owner, balance=0):
        if not owner or not owner.strip():
            raise ValueError("owner is required")
        if balance < 0:
            raise ValueError("XXinitial balance cannot be negativeXX")
        self.owner = owner.strip()
        self.balance = float(balance)
    def xǁBankAccountǁ__init____mutmut_12(self, owner, balance=0):
        if not owner or not owner.strip():
            raise ValueError("owner is required")
        if balance < 0:
            raise ValueError("INITIAL BALANCE CANNOT BE NEGATIVE")
        self.owner = owner.strip()
        self.balance = float(balance)
    def xǁBankAccountǁ__init____mutmut_13(self, owner, balance=0):
        if not owner or not owner.strip():
            raise ValueError("owner is required")
        if balance < 0:
            raise ValueError("initial balance cannot be negative")
        self.owner = None
        self.balance = float(balance)
    def xǁBankAccountǁ__init____mutmut_14(self, owner, balance=0):
        if not owner or not owner.strip():
            raise ValueError("owner is required")
        if balance < 0:
            raise ValueError("initial balance cannot be negative")
        self.owner = owner.strip()
        self.balance = None
    def xǁBankAccountǁ__init____mutmut_15(self, owner, balance=0):
        if not owner or not owner.strip():
            raise ValueError("owner is required")
        if balance < 0:
            raise ValueError("initial balance cannot be negative")
        self.owner = owner.strip()
        self.balance = float(None)

    @_mutmut_mutated(mutants_xǁBankAccountǁdeposit__mutmut)
    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("deposit must be positive")
        self.balance += amount
        return self.balance

    def xǁBankAccountǁdeposit__mutmut_orig(self, amount):
        if amount <= 0:
            raise ValueError("deposit must be positive")
        self.balance += amount
        return self.balance

    def xǁBankAccountǁdeposit__mutmut_1(self, amount):
        if amount < 0:
            raise ValueError("deposit must be positive")
        self.balance += amount
        return self.balance

    def xǁBankAccountǁdeposit__mutmut_2(self, amount):
        if amount <= 1:
            raise ValueError("deposit must be positive")
        self.balance += amount
        return self.balance

    def xǁBankAccountǁdeposit__mutmut_3(self, amount):
        if amount <= 0:
            raise ValueError(None)
        self.balance += amount
        return self.balance

    def xǁBankAccountǁdeposit__mutmut_4(self, amount):
        if amount <= 0:
            raise ValueError("XXdeposit must be positiveXX")
        self.balance += amount
        return self.balance

    def xǁBankAccountǁdeposit__mutmut_5(self, amount):
        if amount <= 0:
            raise ValueError("DEPOSIT MUST BE POSITIVE")
        self.balance += amount
        return self.balance

    def xǁBankAccountǁdeposit__mutmut_6(self, amount):
        if amount <= 0:
            raise ValueError("deposit must be positive")
        self.balance = amount
        return self.balance

    def xǁBankAccountǁdeposit__mutmut_7(self, amount):
        if amount <= 0:
            raise ValueError("deposit must be positive")
        self.balance -= amount
        return self.balance

    @_mutmut_mutated(mutants_xǁBankAccountǁwithdraw__mutmut)
    def withdraw(self, amount):
        if amount <= 0:
            raise ValueError("withdrawal must be positive")
        if amount > self.balance:
            raise ValueError("insufficient funds")
        self.balance -= amount
        return self.balance

    def xǁBankAccountǁwithdraw__mutmut_orig(self, amount):
        if amount <= 0:
            raise ValueError("withdrawal must be positive")
        if amount > self.balance:
            raise ValueError("insufficient funds")
        self.balance -= amount
        return self.balance

    def xǁBankAccountǁwithdraw__mutmut_1(self, amount):
        if amount < 0:
            raise ValueError("withdrawal must be positive")
        if amount > self.balance:
            raise ValueError("insufficient funds")
        self.balance -= amount
        return self.balance

    def xǁBankAccountǁwithdraw__mutmut_2(self, amount):
        if amount <= 1:
            raise ValueError("withdrawal must be positive")
        if amount > self.balance:
            raise ValueError("insufficient funds")
        self.balance -= amount
        return self.balance

    def xǁBankAccountǁwithdraw__mutmut_3(self, amount):
        if amount <= 0:
            raise ValueError(None)
        if amount > self.balance:
            raise ValueError("insufficient funds")
        self.balance -= amount
        return self.balance

    def xǁBankAccountǁwithdraw__mutmut_4(self, amount):
        if amount <= 0:
            raise ValueError("XXwithdrawal must be positiveXX")
        if amount > self.balance:
            raise ValueError("insufficient funds")
        self.balance -= amount
        return self.balance

    def xǁBankAccountǁwithdraw__mutmut_5(self, amount):
        if amount <= 0:
            raise ValueError("WITHDRAWAL MUST BE POSITIVE")
        if amount > self.balance:
            raise ValueError("insufficient funds")
        self.balance -= amount
        return self.balance

    def xǁBankAccountǁwithdraw__mutmut_6(self, amount):
        if amount <= 0:
            raise ValueError("withdrawal must be positive")
        if amount >= self.balance:
            raise ValueError("insufficient funds")
        self.balance -= amount
        return self.balance

    def xǁBankAccountǁwithdraw__mutmut_7(self, amount):
        if amount <= 0:
            raise ValueError("withdrawal must be positive")
        if amount > self.balance:
            raise ValueError(None)
        self.balance -= amount
        return self.balance

    def xǁBankAccountǁwithdraw__mutmut_8(self, amount):
        if amount <= 0:
            raise ValueError("withdrawal must be positive")
        if amount > self.balance:
            raise ValueError("XXinsufficient fundsXX")
        self.balance -= amount
        return self.balance

    def xǁBankAccountǁwithdraw__mutmut_9(self, amount):
        if amount <= 0:
            raise ValueError("withdrawal must be positive")
        if amount > self.balance:
            raise ValueError("INSUFFICIENT FUNDS")
        self.balance -= amount
        return self.balance

    def xǁBankAccountǁwithdraw__mutmut_10(self, amount):
        if amount <= 0:
            raise ValueError("withdrawal must be positive")
        if amount > self.balance:
            raise ValueError("insufficient funds")
        self.balance = amount
        return self.balance

    def xǁBankAccountǁwithdraw__mutmut_11(self, amount):
        if amount <= 0:
            raise ValueError("withdrawal must be positive")
        if amount > self.balance:
            raise ValueError("insufficient funds")
        self.balance += amount
        return self.balance

    @_mutmut_mutated(mutants_xǁBankAccountǁtransfer_to__mutmut)
    def transfer_to(self, other, amount):
        if not isinstance(other, BankAccount):
            raise TypeError("destination must be a BankAccount")
        self.withdraw(amount)
        other.deposit(amount)
        return self.balance, other.balance

    def xǁBankAccountǁtransfer_to__mutmut_orig(self, other, amount):
        if not isinstance(other, BankAccount):
            raise TypeError("destination must be a BankAccount")
        self.withdraw(amount)
        other.deposit(amount)
        return self.balance, other.balance

    def xǁBankAccountǁtransfer_to__mutmut_1(self, other, amount):
        if isinstance(other, BankAccount):
            raise TypeError("destination must be a BankAccount")
        self.withdraw(amount)
        other.deposit(amount)
        return self.balance, other.balance

    def xǁBankAccountǁtransfer_to__mutmut_2(self, other, amount):
        if not isinstance(other, BankAccount):
            raise TypeError(None)
        self.withdraw(amount)
        other.deposit(amount)
        return self.balance, other.balance

    def xǁBankAccountǁtransfer_to__mutmut_3(self, other, amount):
        if not isinstance(other, BankAccount):
            raise TypeError("XXdestination must be a BankAccountXX")
        self.withdraw(amount)
        other.deposit(amount)
        return self.balance, other.balance

    def xǁBankAccountǁtransfer_to__mutmut_4(self, other, amount):
        if not isinstance(other, BankAccount):
            raise TypeError("destination must be a bankaccount")
        self.withdraw(amount)
        other.deposit(amount)
        return self.balance, other.balance

    def xǁBankAccountǁtransfer_to__mutmut_5(self, other, amount):
        if not isinstance(other, BankAccount):
            raise TypeError("DESTINATION MUST BE A BANKACCOUNT")
        self.withdraw(amount)
        other.deposit(amount)
        return self.balance, other.balance

    def xǁBankAccountǁtransfer_to__mutmut_6(self, other, amount):
        if not isinstance(other, BankAccount):
            raise TypeError("destination must be a BankAccount")
        self.withdraw(None)
        other.deposit(amount)
        return self.balance, other.balance

    def xǁBankAccountǁtransfer_to__mutmut_7(self, other, amount):
        if not isinstance(other, BankAccount):
            raise TypeError("destination must be a BankAccount")
        self.withdraw(amount)
        other.deposit(None)
        return self.balance, other.balance

mutants_xǁBankAccountǁ__init____mutmut['_mutmut_orig'] = _mutmut_get_class_attribute(BankAccount, 'xǁBankAccountǁ__init____mutmut_orig') # type: ignore # mutmut generated
mutants_xǁBankAccountǁ__init____mutmut['xǁBankAccountǁ__init____mutmut_1'] = _mutmut_get_class_attribute(BankAccount, 'xǁBankAccountǁ__init____mutmut_1') # type: ignore # mutmut generated
mutants_xǁBankAccountǁ__init____mutmut['xǁBankAccountǁ__init____mutmut_2'] = _mutmut_get_class_attribute(BankAccount, 'xǁBankAccountǁ__init____mutmut_2') # type: ignore # mutmut generated
mutants_xǁBankAccountǁ__init____mutmut['xǁBankAccountǁ__init____mutmut_3'] = _mutmut_get_class_attribute(BankAccount, 'xǁBankAccountǁ__init____mutmut_3') # type: ignore # mutmut generated
mutants_xǁBankAccountǁ__init____mutmut['xǁBankAccountǁ__init____mutmut_4'] = _mutmut_get_class_attribute(BankAccount, 'xǁBankAccountǁ__init____mutmut_4') # type: ignore # mutmut generated
mutants_xǁBankAccountǁ__init____mutmut['xǁBankAccountǁ__init____mutmut_5'] = _mutmut_get_class_attribute(BankAccount, 'xǁBankAccountǁ__init____mutmut_5') # type: ignore # mutmut generated
mutants_xǁBankAccountǁ__init____mutmut['xǁBankAccountǁ__init____mutmut_6'] = _mutmut_get_class_attribute(BankAccount, 'xǁBankAccountǁ__init____mutmut_6') # type: ignore # mutmut generated
mutants_xǁBankAccountǁ__init____mutmut['xǁBankAccountǁ__init____mutmut_7'] = _mutmut_get_class_attribute(BankAccount, 'xǁBankAccountǁ__init____mutmut_7') # type: ignore # mutmut generated
mutants_xǁBankAccountǁ__init____mutmut['xǁBankAccountǁ__init____mutmut_8'] = _mutmut_get_class_attribute(BankAccount, 'xǁBankAccountǁ__init____mutmut_8') # type: ignore # mutmut generated
mutants_xǁBankAccountǁ__init____mutmut['xǁBankAccountǁ__init____mutmut_9'] = _mutmut_get_class_attribute(BankAccount, 'xǁBankAccountǁ__init____mutmut_9') # type: ignore # mutmut generated
mutants_xǁBankAccountǁ__init____mutmut['xǁBankAccountǁ__init____mutmut_10'] = _mutmut_get_class_attribute(BankAccount, 'xǁBankAccountǁ__init____mutmut_10') # type: ignore # mutmut generated
mutants_xǁBankAccountǁ__init____mutmut['xǁBankAccountǁ__init____mutmut_11'] = _mutmut_get_class_attribute(BankAccount, 'xǁBankAccountǁ__init____mutmut_11') # type: ignore # mutmut generated
mutants_xǁBankAccountǁ__init____mutmut['xǁBankAccountǁ__init____mutmut_12'] = _mutmut_get_class_attribute(BankAccount, 'xǁBankAccountǁ__init____mutmut_12') # type: ignore # mutmut generated
mutants_xǁBankAccountǁ__init____mutmut['xǁBankAccountǁ__init____mutmut_13'] = _mutmut_get_class_attribute(BankAccount, 'xǁBankAccountǁ__init____mutmut_13') # type: ignore # mutmut generated
mutants_xǁBankAccountǁ__init____mutmut['xǁBankAccountǁ__init____mutmut_14'] = _mutmut_get_class_attribute(BankAccount, 'xǁBankAccountǁ__init____mutmut_14') # type: ignore # mutmut generated
mutants_xǁBankAccountǁ__init____mutmut['xǁBankAccountǁ__init____mutmut_15'] = _mutmut_get_class_attribute(BankAccount, 'xǁBankAccountǁ__init____mutmut_15') # type: ignore # mutmut generated

mutants_xǁBankAccountǁdeposit__mutmut['_mutmut_orig'] = _mutmut_get_class_attribute(BankAccount, 'xǁBankAccountǁdeposit__mutmut_orig') # type: ignore # mutmut generated
mutants_xǁBankAccountǁdeposit__mutmut['xǁBankAccountǁdeposit__mutmut_1'] = _mutmut_get_class_attribute(BankAccount, 'xǁBankAccountǁdeposit__mutmut_1') # type: ignore # mutmut generated
mutants_xǁBankAccountǁdeposit__mutmut['xǁBankAccountǁdeposit__mutmut_2'] = _mutmut_get_class_attribute(BankAccount, 'xǁBankAccountǁdeposit__mutmut_2') # type: ignore # mutmut generated
mutants_xǁBankAccountǁdeposit__mutmut['xǁBankAccountǁdeposit__mutmut_3'] = _mutmut_get_class_attribute(BankAccount, 'xǁBankAccountǁdeposit__mutmut_3') # type: ignore # mutmut generated
mutants_xǁBankAccountǁdeposit__mutmut['xǁBankAccountǁdeposit__mutmut_4'] = _mutmut_get_class_attribute(BankAccount, 'xǁBankAccountǁdeposit__mutmut_4') # type: ignore # mutmut generated
mutants_xǁBankAccountǁdeposit__mutmut['xǁBankAccountǁdeposit__mutmut_5'] = _mutmut_get_class_attribute(BankAccount, 'xǁBankAccountǁdeposit__mutmut_5') # type: ignore # mutmut generated
mutants_xǁBankAccountǁdeposit__mutmut['xǁBankAccountǁdeposit__mutmut_6'] = _mutmut_get_class_attribute(BankAccount, 'xǁBankAccountǁdeposit__mutmut_6') # type: ignore # mutmut generated
mutants_xǁBankAccountǁdeposit__mutmut['xǁBankAccountǁdeposit__mutmut_7'] = _mutmut_get_class_attribute(BankAccount, 'xǁBankAccountǁdeposit__mutmut_7') # type: ignore # mutmut generated

mutants_xǁBankAccountǁwithdraw__mutmut['_mutmut_orig'] = _mutmut_get_class_attribute(BankAccount, 'xǁBankAccountǁwithdraw__mutmut_orig') # type: ignore # mutmut generated
mutants_xǁBankAccountǁwithdraw__mutmut['xǁBankAccountǁwithdraw__mutmut_1'] = _mutmut_get_class_attribute(BankAccount, 'xǁBankAccountǁwithdraw__mutmut_1') # type: ignore # mutmut generated
mutants_xǁBankAccountǁwithdraw__mutmut['xǁBankAccountǁwithdraw__mutmut_2'] = _mutmut_get_class_attribute(BankAccount, 'xǁBankAccountǁwithdraw__mutmut_2') # type: ignore # mutmut generated
mutants_xǁBankAccountǁwithdraw__mutmut['xǁBankAccountǁwithdraw__mutmut_3'] = _mutmut_get_class_attribute(BankAccount, 'xǁBankAccountǁwithdraw__mutmut_3') # type: ignore # mutmut generated
mutants_xǁBankAccountǁwithdraw__mutmut['xǁBankAccountǁwithdraw__mutmut_4'] = _mutmut_get_class_attribute(BankAccount, 'xǁBankAccountǁwithdraw__mutmut_4') # type: ignore # mutmut generated
mutants_xǁBankAccountǁwithdraw__mutmut['xǁBankAccountǁwithdraw__mutmut_5'] = _mutmut_get_class_attribute(BankAccount, 'xǁBankAccountǁwithdraw__mutmut_5') # type: ignore # mutmut generated
mutants_xǁBankAccountǁwithdraw__mutmut['xǁBankAccountǁwithdraw__mutmut_6'] = _mutmut_get_class_attribute(BankAccount, 'xǁBankAccountǁwithdraw__mutmut_6') # type: ignore # mutmut generated
mutants_xǁBankAccountǁwithdraw__mutmut['xǁBankAccountǁwithdraw__mutmut_7'] = _mutmut_get_class_attribute(BankAccount, 'xǁBankAccountǁwithdraw__mutmut_7') # type: ignore # mutmut generated
mutants_xǁBankAccountǁwithdraw__mutmut['xǁBankAccountǁwithdraw__mutmut_8'] = _mutmut_get_class_attribute(BankAccount, 'xǁBankAccountǁwithdraw__mutmut_8') # type: ignore # mutmut generated
mutants_xǁBankAccountǁwithdraw__mutmut['xǁBankAccountǁwithdraw__mutmut_9'] = _mutmut_get_class_attribute(BankAccount, 'xǁBankAccountǁwithdraw__mutmut_9') # type: ignore # mutmut generated
mutants_xǁBankAccountǁwithdraw__mutmut['xǁBankAccountǁwithdraw__mutmut_10'] = _mutmut_get_class_attribute(BankAccount, 'xǁBankAccountǁwithdraw__mutmut_10') # type: ignore # mutmut generated
mutants_xǁBankAccountǁwithdraw__mutmut['xǁBankAccountǁwithdraw__mutmut_11'] = _mutmut_get_class_attribute(BankAccount, 'xǁBankAccountǁwithdraw__mutmut_11') # type: ignore # mutmut generated

mutants_xǁBankAccountǁtransfer_to__mutmut['_mutmut_orig'] = _mutmut_get_class_attribute(BankAccount, 'xǁBankAccountǁtransfer_to__mutmut_orig') # type: ignore # mutmut generated
mutants_xǁBankAccountǁtransfer_to__mutmut['xǁBankAccountǁtransfer_to__mutmut_1'] = _mutmut_get_class_attribute(BankAccount, 'xǁBankAccountǁtransfer_to__mutmut_1') # type: ignore # mutmut generated
mutants_xǁBankAccountǁtransfer_to__mutmut['xǁBankAccountǁtransfer_to__mutmut_2'] = _mutmut_get_class_attribute(BankAccount, 'xǁBankAccountǁtransfer_to__mutmut_2') # type: ignore # mutmut generated
mutants_xǁBankAccountǁtransfer_to__mutmut['xǁBankAccountǁtransfer_to__mutmut_3'] = _mutmut_get_class_attribute(BankAccount, 'xǁBankAccountǁtransfer_to__mutmut_3') # type: ignore # mutmut generated
mutants_xǁBankAccountǁtransfer_to__mutmut['xǁBankAccountǁtransfer_to__mutmut_4'] = _mutmut_get_class_attribute(BankAccount, 'xǁBankAccountǁtransfer_to__mutmut_4') # type: ignore # mutmut generated
mutants_xǁBankAccountǁtransfer_to__mutmut['xǁBankAccountǁtransfer_to__mutmut_5'] = _mutmut_get_class_attribute(BankAccount, 'xǁBankAccountǁtransfer_to__mutmut_5') # type: ignore # mutmut generated
mutants_xǁBankAccountǁtransfer_to__mutmut['xǁBankAccountǁtransfer_to__mutmut_6'] = _mutmut_get_class_attribute(BankAccount, 'xǁBankAccountǁtransfer_to__mutmut_6') # type: ignore # mutmut generated
mutants_xǁBankAccountǁtransfer_to__mutmut['xǁBankAccountǁtransfer_to__mutmut_7'] = _mutmut_get_class_attribute(BankAccount, 'xǁBankAccountǁtransfer_to__mutmut_7') # type: ignore # mutmut generated
