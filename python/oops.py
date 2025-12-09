# class emp:
#     name=""
#     def display(self):
#         self.name="priya"
#         n1=88
#         print("welcome",self.name,n1)
# e1=emp()
# e1.display()

# class empty:

#     pass

# e2=empty()
# print(type(e2))

# #static class
# class maths:
#     @staticmethod
#     def add(a,b):
#         return a+b
#     @staticmethod
#     def sub(a,b):
#         return a-b
# print(maths.add(9,8))

# #class method
# class demo:
#     cnt=0
#     @classmethod
#     def inc(cls):
#         cls.cnt+=1
#         return cls.cnt
# print(demo.inc())
# obj=demo()
# print(obj.inc())


# class std:
#     def show(self):
#         print("student name:")
# s=std()
# s1=std()
# print(id(s))
# print(id(s1)) #diff id which means diff id which is diff memoryspace
# s.show()
#singleton class
# class std:
#     _instance=None
#     def __new__(cls):
#         if cls._instance is None:
#             cls._instance=super().__new__(cls)
#         return cls._instance
       
# s=std()
# s1=std()
# print(id(s))
# print(id(s1)) 
# print(s is s1)
#output
#1789072534432
# 1789072534432
# True

#LogMixin class
# class LogMixin:
#     def log(self,msg):
#         print(f"[LOG]:{msg}")
# class Car(LogMixin):
#     def drive(self):
#         self.log("car is started driving")
#         print("car is driving")
# class Bike(LogMixin):
#     def ride(self):
#         self.log("bike started riding")
#         print("bike is riding")

# c=Car()
# c.drive()
# b=Bike()
# b.ride()

#meta class -> class to a class
#data and frozen class

from dataclasses import dataclass
@dataclass(frozen=True)
class info:
    name:str
    age:int
l1=info(101,"karthika")
print(l1.age)
l1.name="priya"
print(l1.name)



