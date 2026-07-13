class main:
    def __init__(self):
        pass

    def run(self):
        print("Welcome to ABBC digital bank")
        self.login()

    def login(self):
        print("Please enter your username and password to login")
        username = input("Username: ")
        password = input("Password: ")
        if username == "admin" and password == "admin":
            print("Login successful")
        else:
            print("Invalid username or password or you are not an admin")
            return self.login()

class Bank:
    def __init__(self):
        self.id = 0
        self.name = ""
        self.Customers = []

class User:
    def __init__(self, username, password):
        self.username = username
        self.password = password

    def Username(username):
        return username
    
    def Password(password):
        return password

class Admin(User):
    def __init__(self, username, password):
        super().__init__(username, password)
        
class Customer:
    def __init__(self, name, account):
        self.name = name
        self.account = account

class Account:
    def __init__(self, account_number, balance):
        self.account_number = account_number
        self.balance = balance


main().run()