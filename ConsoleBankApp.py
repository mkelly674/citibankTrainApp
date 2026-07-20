from abc import ABC, abstractmethod

# ==========================================
# MODEL CLASSES & INTERFACES
# ==========================================


class AccountOperations(ABC):
    @abstractmethod
    def deposit(self, amount):
        pass

    @abstractmethod
    def withdraw(self, amount):
        pass

    @abstractmethod
    def transfer(self, amount, target_account):
        pass


class Account(AccountOperations):
    def __init__(self, account_id=None, balance=0.0, owner_username=None):
        self.id = account_id
        self.balance = balance
        self.owner_username = owner_username
        self.account_type = self.__class__.__name__.replace("Account", "").lower()

    def deposit(self, amount):
        amount = float(amount)
        if amount <= 0:
            raise ValueError("Deposit amount must be positive")
        self.balance += amount
        return self.balance

    def withdraw(self, amount):
        amount = float(amount)
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive")
        if amount > self.balance:
            raise ValueError("Insufficient balance")
        self.balance -= amount
        return self.balance

    def transfer(self, amount, target_account):
        amount = float(amount)
        if target_account is None:
            raise ValueError("Target account is required")
        if target_account.id == self.id and target_account.owner_username == self.owner_username:
            raise ValueError("Cannot transfer to the same account")
        self.withdraw(amount)
        target_account.deposit(amount)
        return self.balance, target_account.balance


class CheckingAccount(Account):
    pass


class SavingsAccount(Account):
    pass


class User(ABC):
    def __init__(self, username="", password=""):
        self._username = username
        self._password = password

    @property
    def username(self):
        return self._username

    @username.setter
    def username(self, value):
        self._username = value

    @property
    def password(self):
        return self._password

    @password.setter
    def password(self, value):
        self._password = value

    @abstractmethod
    def get_user_type(self):
        pass


class Admin(User):
    def __init__(self, username="", password=""):
        super().__init__(username, password)

    def get_user_type(self):
        return "admin"


class Customer(User):
    def __init__(self, username="", password="", accounts=None):
        super().__init__(username, password)
        self.accounts = accounts if accounts is not None else []

    def get_user_type(self):
        return "customer"


class Bank:
    def __init__(self, bank_id, name, customers=None):
        self._id = bank_id
        self._name = name
        self._customers = customers if customers is not None else []

    @property
    def id(self):
        return self._id

    @id.setter
    def id(self, value):
        self._id = value

    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, value):
        self._name = value

    @property
    def customers(self):
        return self._customers

    @customers.setter
    def customers(self, value):
        self._customers = value


# ==========================================
# RUNNER LOGIC
# ==========================================


class Runner:
    users = []
    accounts = []
    bank = None

    @classmethod
    def initialize_users(cls):
        cls.users = []
        cls.accounts = []

        admin = Admin("admin", "admin123")
        cls.users.append(admin)

        customers = [
            Customer("rohit", "rohit123"),
            Customer("mohit", "mohit123"),
            Customer("shobhit", "shobhit123"),
        ]

        cls.users.extend(customers)
        cls.bank = Bank(1, "ABC Digital Bank", customers)

        account_id = 1001
        for customer in customers:
            checking = CheckingAccount(account_id=account_id, balance=0.0, owner_username=customer.username)
            account_id += 1
            savings = SavingsAccount(account_id=account_id, balance=0.0, owner_username=customer.username)
            account_id += 1

            customer.accounts.extend([checking, savings])
            cls.accounts.extend([checking, savings])

    @classmethod
    def print_message(cls, message):
        print(message)

    @classmethod
    def login(cls):
        print("Please enter your username and password separated by a space")
        entered_username_password = input().strip()

        parts = entered_username_password.split()
        if len(parts) < 2:
            return None

        entered_username = parts[0]
        entered_password = parts[1]

        for user in cls.users:
            if entered_username == user.username and entered_password == user.password:
                return user

        return None

    @classmethod
    def find_account(cls, account_id):
        for account in cls.accounts:
            if account.id == account_id:
                return account
        return None

    @classmethod
    def get_customer_accounts(cls, customer):
        return [account for account in cls.accounts if account.owner_username == customer.username]

    @classmethod
    def get_account_by_type(cls, customer, account_type):
        for account in cls.get_customer_accounts(customer):
            if account.account_type.lower() == account_type.lower():
                return account
        return None

    @classmethod
    def prompt_amount(cls, prompt):
        while True:
            amount = input(prompt).strip()
            try:
                return float(amount)
            except ValueError:
                print("Please enter a valid number")

    @classmethod
    def view_all_accounts(cls):
        if not cls.accounts:
            print("No accounts found")
            return

        print("\nAll accounts:")
        for account in cls.accounts:
            print(
                f"ID: {account.id} | Owner: {account.owner_username} | "
                f"Type: {account.account_type.capitalize()} | Balance: {account.balance:.2f}"
            )

    @classmethod
    def delete_account(cls):
        cls.view_all_accounts()
        account_id = input("Enter the account ID to delete: ").strip()
        try:
            account_id = int(account_id)
        except ValueError:
            print("Invalid account ID")
            return

        account = cls.find_account(account_id)
        if account is None:
            print("Account not found")
            return

        cls.accounts = [item for item in cls.accounts if item.id != account_id]
        for user in cls.users:
            if isinstance(user, Customer):
                user.accounts = [item for item in user.accounts if item.id != account_id]

        print(f"Account {account_id} deleted")

    @classmethod
    def change_account_balance(cls):
        cls.view_all_accounts()
        account_id = input("Enter the account ID to update: ").strip()
        try:
            account_id = int(account_id)
        except ValueError:
            print("Invalid account ID")
            return

        account = cls.find_account(account_id)
        if account is None:
            print("Account not found")
            return

        new_balance = cls.prompt_amount("Enter the new balance: ")
        account.balance = new_balance
        print(f"Balance updated for account {account_id}: {account.balance:.2f}")

    @classmethod
    def view_customer_balances(cls, customer):
        accounts = cls.get_customer_accounts(customer)
        if not accounts:
            print("No accounts found for this customer")
            return

        print(f"\nBalances for {customer.username}:")
        for account in accounts:
            print(f"{account.account_type.capitalize()} ({account.id}): {account.balance:.2f}")

    @classmethod
    def customer_deposit(cls, customer):
        account_type = input("Enter account type to deposit into (checking/savings): ").strip().lower()
        account = cls.get_account_by_type(customer, account_type)
        if account is None:
            print("Account not found")
            return

        amount = cls.prompt_amount("Enter deposit amount: ")
        try:
            account.deposit(amount)
            print(f"Deposited {amount:.2f} into {account.account_type} account. New balance: {account.balance:.2f}")
        except ValueError as error:
            print(error)

    @classmethod
    def customer_withdraw(cls, customer):
        account_type = input("Enter account type to withdraw from (checking/savings): ").strip().lower()
        account = cls.get_account_by_type(customer, account_type)
        if account is None:
            print("Account not found")
            return

        amount = cls.prompt_amount("Enter withdrawal amount: ")
        try:
            account.withdraw(amount)
            print(f"Withdrew {amount:.2f} from {account.account_type} account. New balance: {account.balance:.2f}")
        except ValueError as error:
            print(error)

    @classmethod
    def customer_transfer(cls, customer):
        source_type = input("Enter source account type (checking/savings): ").strip().lower()
        target_type = input("Enter target account type (checking/savings): ").strip().lower()

        if source_type == target_type:
            print("Choose different account types to transfer between")
            return

        source_account = cls.get_account_by_type(customer, source_type)
        target_account = cls.get_account_by_type(customer, target_type)

        if source_account is None or target_account is None:
            print("One or both accounts were not found")
            return

        amount = cls.prompt_amount("Enter transfer amount: ")
        try:
            source_account.transfer(amount, target_account)
            print(
                f"Transferred {amount:.2f} from {source_account.account_type} to {target_account.account_type}. "
                f"New balances: {source_account.account_type} {source_account.balance:.2f}, {target_account.account_type} {target_account.balance:.2f}"
            )
        except ValueError as error:
            print(error)

    @classmethod
    def admin_dashboard(cls, admin_user):
        print("Welcome admin")
        while True:
            print("\nAdmin Menu")
            print("1. View all accounts")
            print("2. Delete an account")
            print("3. Change account balance")
            print("4. Logout")
            choice = input("Enter your option: ").strip()

            if choice == "1":
                cls.view_all_accounts()
            elif choice == "2":
                cls.delete_account()
            elif choice == "3":
                cls.change_account_balance()
            elif choice == "4":
                break
            else:
                print("Invalid option")

    @classmethod
    def customer_dashboard(cls, customer):
        print(f"Welcome customer, {customer.username}")
        while True:
            print("\nCustomer Menu")
            print("1. View balances")
            print("2. Deposit")
            print("3. Withdraw")
            print("4. Transfer between accounts")
            print("5. Logout")
            choice = input("Enter your option: ").strip()

            if choice == "1":
                cls.view_customer_balances(customer)
            elif choice == "2":
                cls.customer_deposit(customer)
            elif choice == "3":
                cls.customer_withdraw(customer)
            elif choice == "4":
                cls.customer_transfer(customer)
            elif choice == "5":
                break
            else:
                print("Invalid option")

    @classmethod
    def main(cls):
        cls.initialize_users()
        cls.print_message("Welcome to ABC Digital Bank")

        while True:
            user = cls.login()
            if user is None:
                print("Invalid Credentials")
                continue

            if user.get_user_type() == "admin":
                cls.admin_dashboard(user)
            else:
                cls.customer_dashboard(user)

            continue_option = input("Do you want to continue? Press y/n: ").strip().lower()
            if continue_option == 'n':
                break


if __name__ == "__main__":
    Runner.main()