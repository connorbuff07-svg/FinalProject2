from gui import *
import csv


class Logic(QtWidgets.QMainWindow, Ui_ATM):
    """
    Logic for the ATM GUI

    The logic class connects the GUI with the following:
        User login based on accounts.csv file
        Associates the checking and savings balances for the user
        Executes the deposit and withdraw operations
        Updates balance changes to a new transactions.csv
    """
    def __init__(self):
        """
        Enables ATM Logic, sets up UI

        Sets current user information to None, sets balances to 0.0,
        hides controls and errors that should not appear before login
        connects all button and radios to functions
        """
        super().__init__()
        self.setupUi(self)

        #sets current user and balance to zero
        self.current_first = None
        self.current_last = None
        self.current_pin = None
        self.checking_balance = 0.0
        self.saving_balance = 0.0

        #hides buttons
        self.welcome_label.hide()
        self.option_label.hide()
        self.checking_radio.hide()
        self.saving_radio.hide()
        self.deposit_radio.hide()
        self.withdrawl_radio.hide()
        self.amnt_input.hide()
        self.amnt_label.hide()
        self.amnt_error.hide()
        self.balance_label.hide()
        self.firstname_error.hide()
        self.lastname_error.hide()
        self.pin_error.hide()
        self.amnt_error.hide()
        self.enter_button.hide()
        self.balance_label.hide()
        self.checking_saving_error.hide()
        self.depo_withdraw_error.hide()
        self.amnt_error.hide()

        #pairs search with login function
        self.search_button.clicked.connect(self.login)
        #pairs enter with transaction function
        self.enter_button.clicked.connect(self.deposit_withdraw)
        #sets checking/saving radio to update_balance_label
        self.checking_radio.toggled.connect(self.update_balance_label)
        self.saving_radio.toggled.connect(self.update_balance_label)
        #sets exit button to close method
        self.exit_button.clicked.connect(self.close)



    #checks if there is a row where first/last name and pin match
    def check_login(self,first , last, pin) -> dict | None:
        """
        Searches accounts.csv for user information that matches the given inputs

        Parameters
        ----------
        first : str
            First name inputted by user
        last :str
            Last name inputted by user
        pin : str
            PIN inputted by user
        Returns
        _______
        dict | None
            The matching account row as a dictionary if found,
            otherwise None
        """
        try:

            with open("accounts.csv", newline="") as file: #opens file and looks for first, and last name and pin
                reader = csv.DictReader(file) #reads file
                for row in reader:
                    if (row["first_name"].lower() == first.lower() and
                            row["last_name"].lower() == last.lower() and
                            row["pin"] == pin):
                        return row
        except FileNotFoundError:
            return None
        return None

    #accounts for multiple combinations of errors
    # as well as the rest of the login process
    def login(self) -> None:
        """
        Handles the login when the search button is clicked

        Checks input fields, checks accounts.csv for matching account,
        sets current user and balances if found, and shows main controls.
        Displays respective error messages based on certain inputs

        """
        # Hide previous errors
        self.firstname_error.hide()
        self.lastname_error.hide()
        self.pin_error.hide()

        #sets first/last/pin to respective values
        first = self.firstname_input.text().strip()
        last = self.lastname_input.text().strip()
        pin = self.pin_input.text().strip()

        #checks if first/last name and pin inputs are empty
        #if empty, displays error message
        is_empty = False
        if not first:
            self.firstname_error.setText("Enter a Valid First Name")
            self.firstname_error.show()
            is_empty = True
        if not last:
            self.lastname_error.setText("Enter a Valid Last Name")
            self.lastname_error.show()
            is_empty = True
        if not pin:
            self.pin_error.setText("Enter a Valid Pin")
            self.pin_error.show()
            is_empty = True

        if is_empty:
            return

        #creates values for if first/last name and pin exist
        # as well as if there is a matching account

        #down the line these allow values to be stored to the csv file
        first_exists = False
        last_exists = False
        pin_exists = False
        matching_account = None

        #I did have ChatGPT help me with this block of code
        with open("accounts.csv", newline="") as file:
            reader = csv.DictReader(file)
            for row in reader:
                if row["first_name"].lower() == first.lower():
                    first_exists = True
                if row["last_name"].lower() == last.lower():
                    last_exists = True
                if row["pin"] == pin:
                    pin_exists = True
                if (row["first_name"].lower() == first.lower() and
                        row["last_name"].lower() == last.lower() and
                        row["pin"] == pin):
                    matching_account = row



        #if all names and values match,login is successful
        if matching_account is not None:
            self.current_first = matching_account["first_name"]
            self.current_last = matching_account["last_name"]
            self.current_pin = matching_account["pin"]

            #sets checking and saving account values to users
            #without this starting money is 0
            self.checking_balance = float(matching_account['checkings'])
            self.saving_balance = float(matching_account['savings'])


            self.welcome_label.setText(f"Welcome {self.current_first} {self.current_last}")
            self.show_main_controls()
            return

        #error messages if first/last and pin are incorrect
        if not first_exists:
            self.firstname_error.setText("Enter a Valid First Name")
            self.firstname_error.show()
        if not last_exists:
            self.lastname_error.setText("Enter a Valid Last Name")
            self.lastname_error.show()
        if not pin_exists:
            self.pin_error.setText("Enter a Valid PIN")
            self.pin_error.show()


    def show_main_controls(self) -> None:
        """
        Shows the rest of the controls after a successful login
        """
        self.welcome_label.show()
        self.option_label.show()
        self.checking_radio.show()
        self.saving_radio.show()
        self.deposit_radio.show()
        self.withdrawl_radio.show()
        self.amnt_input.show()
        self.amnt_label.show()
        self.enter_button.show()

    def update_balance_label(self) -> None:
        """
        Updates the balance label depending on which account is selected

        Shows either checking balance or saving balance
        """
        #sets balance_label text to checking/saving amount
        if self.checking_radio.isChecked():
            self.balance_label.setText(f'Your checking account balance is ${self.checking_balance:.2f}')
            self.balance_label.show()
        elif self.saving_radio.isChecked():
            self.balance_label.setText(f'Your saving account balance is ${self.saving_balance:.2f}')
            self.balance_label.show()

    def deposit_withdraw(self) -> None:
        """
        Executes a deposit or withdraw based on user choice

        Validates:
            If transaction type is selected
            If an account is selected
            If entered amount is a valid positive number
            If there are sufficient funds for a withdrawal

        Updates balances and writes them onto the CSV file
        """
        #sets error message if radio buttons are not checked
        if not (self.deposit_radio.isChecked() or self.withdrawl_radio.isChecked()):
            self.depo_withdraw_error.setText("Select Deposit or Withdraw")
            self.depo_withdraw_error.show()
            return
        #sets error message if radios are unchecked
        if not (self.checking_radio.isChecked() or self.saving_radio.isChecked()):
            self.checking_saving_error.setText("Select Checking or Saving")
            self.checking_saving_error.show()
            return
        amount_value = self.amnt_input.text().strip()
        #if amounts value is not a number, it displays error message
        try:
            amount = float(amount_value)
        except ValueError:
            self.amnt_error.setText('Enter a valid number')
            self.amnt_error.show()
            return
        #if amounts value is less than 0, error message is displayed
        if amount <= 0:
            self.amnt_error.setText('Enter an amount greater than 0')
            self.amnt_error.show()
            return
        #if checking radio button is selected it assigns current_balance to checking_balance
        #then assigns account_choice to checking
        if self.checking_radio.isChecked():
            current_balance = self.checking_balance
            account_choice = "checking"
        #same as prior but with savings
        else:
            current_balance = self.saving_balance
            account_choice = "saving"
        #when deposit is selected amount is added to current balance
        if self.deposit_radio.isChecked():
            new_balance = current_balance + amount
        #if not deposit, and the amount requested to withdraw is not greater than total amount
        #money is taken out
        else:
            if amount > current_balance:
                self.amnt_error.setText('Insufficient funds')
                self.amnt_error.show()
                return
            new_balance = current_balance - amount
        if account_choice == "checking":
            self.checking_balance = new_balance
        else:
            self.saving_balance = new_balance

        self.update_balance_label()
        self.amnt_input.clear()
        self.result_to_csv()

    def result_to_csv(self, filename='transactions.csv')-> None:
        """
        Writes updated data to a CSV file

        Reads accounts from account.csv, updates current user info (checking and savings balance)
        and writes all rows to transactions.csv

        Parameters
        __________
        names : str
            Name of CSV file to write updated data to
        """
        rows = []
        names = None
        try:

            with open('accounts.csv', newline='')as file:
                reader = csv.DictReader(file)
                names = reader.fieldnames
                for row in reader:
                    if (row['first_name'].lower() == self.current_first.lower() and
                            row['last_name'].lower() == self.current_last.lower() and
                            row['pin'] == self.current_pin):
                        row['checkings'] = f'{self.checking_balance:.2f}'
                        row['savings'] = f'{self.saving_balance:.2f}'
                    rows.append(row)
        except FileNotFoundError:
            return
        if names is None:
                return
        #creates a new csv file and stores transactions in it
        try:
            with open(filename,'w',newline='')as newfile:
                writer = csv.DictWriter(newfile, fieldnames=names)
                writer.writeheader()
                writer.writerows(rows)
        except OSError:
            return





