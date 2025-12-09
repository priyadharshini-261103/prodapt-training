class account:
    def __init__(self, acc_no:str, acc_owner:str, balance:float):
        self.acc_no = acc_no
        self.acc_owner = acc_owner
        self.balance = balance

    def withdraw(self,amount:float):
        if amount>0 and amount<self.balance:
            self.balance -= amount
            print(f" New balance after withdrawal: {self.balance} ")
            return True
        return False
    
    def deposit(self,amount:float):
        self.balance+=amount
        print(f" New balance after deposit: {self.balance} ")
        return True
    
    


