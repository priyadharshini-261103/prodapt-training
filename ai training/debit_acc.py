from account import account

class debit_acc(account):
    def __init__(self,acc_no:str,acc_owner:str,balance:float,password:str):
        super().__init__(acc_no,acc_owner,balance)
        self.password=password

    def withdraw(self,amount:float,password:str):
        if  password==self.password:
            super().withdraw(amount)
            return True
        return False
    
    def deposit(self,amount:float,password:str):
        if password==self.password:
            super().deposit(amount)
            return True
        return False
    
    

    


