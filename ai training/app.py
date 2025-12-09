from debit_acc import debit_acc 
from credit_acc import credit_acc


class app:
    def main():
        accounts = []
        while True:
            print("""Welcome to standard Chartered Bank 
            
            1. Add new account
            2. Display all accounts
            3. Display account by id
            4. Perform payment
            5. Perform deposit
            6. delete selected account
            7. Exit
            """)
            choice=int(input ("Please enter your choice: "))
            if choice==1:
                print("Please enter the required details")
                acc_type=input("Account Type: ")
                acc_id=input("Account ID: ")
                acc_owner=input("Account Owner: ")
                acc_balance=float(input("Account Balance: "))
                if(acc_type.lower()=="debit"):
                    pwd=input("Enter a password: ")
                    acc=debit_acc(acc_id, acc_owner, acc_balance, pwd)
                else:
                    limit=float(input("Enter credit limit: "))
                    acc=credit_acc(acc_id, acc_owner, acc_balance, limit)

                print("Account created successfully!")

            accounts.append(acc)
            
