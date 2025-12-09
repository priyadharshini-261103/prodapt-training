from account import account

class credit_acc(account):
    def __init__(self,acc_no:str,acc_owner:str,balance:float,bonuspts:int,limit:float):
        super().__init__(acc_no,acc_owner,balance)
        self.bonuspts=bonuspts
        self.limit=limit
        
    def withdraw(self,amount:float):
        if self.limit<=amount:
            super().withdraw(amount)
            self.limit-=amount
            return True
        return False
    
    def deposit(self,amount:float):
        super().deposit(amount)
        self.bonuspts += amount*0.1
        return True
        
    
    

    


