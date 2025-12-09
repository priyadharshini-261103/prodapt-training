# n=int(input())
# if n<0:
#     raise ValueError("age cannot be less than 1")

# try:
#     x=10/0
# except Exception as e:
#     print("error : ",e)
# else: #if there is no error then only else part works
#     print("no error")
# finally:
#     print("works at end in all cases")

#multiple exception
# try:
#     num=int("abc")
#     res=10/0
# # except ZeroDivisionError as e:
# #     print(e)
# # except ValueError as e1:
# #     print(e1)
# except (ZeroDivisionError,ValueError) as e:
#     print(e)

# try:
#     a=[1,2,3,4,5]
#     print(a[10])
# except Exception as e:
#     print(e)

# def valid(age):
#     if age<=0:
#         raise ValueError("wrong input")
#     elif age >18 :
#         print("right to vote ")
# try:
#     valid(-1)
# except Exception as e:
#     print(e)
#custom exception is printing
# wrong input

# try:
#     f=open("smaple.txt","r")
#     f.write("hello")
# except Exception as e:
#     print("error : ",e)
# finally:
#     f.close()
#     print("file closed safely")

#exception propagation
# def func1():
#     return 10/0
# def func2():
    
#     return func1()
# try:
#     func2()
# except Exception as e:
#     print(e)

# try:
#     num=int("xyz")
# except ValueError as e:
#     raise RuntimeError("conversion failed") from e

#ignorance of exception
# import contextlib
# with contextlib.suppress(FileNotFoundError):
#     open("sample.txt")

# import logging
# logging.basicConfig(filename="app.log",level=logging.ERROR)

# try:
#     10/0
# except ZeroDivisionError as e:
#     logging.error("error",exc_info=True)

# x=0
# assert x>0, "it should be greater than zero"
# print("program continues")

# def divide(a,b):
#     assert b!=0, "divide by zero"
#     return a/b
# print(divide(10,0))
# print(divide(10,2))


#custom exception
# class InsufficientFundsError(Exception):
#     pass
# def withdraw(balance,amount):
#     if amount>balance:
#         raise InsufficientFundsError("insufficient balance")
#     return balance-amount
# try:
#     print(withdraw(100,200))
# except InsufficientFundsError as e:
#     print(e)

#nested exception
# try:
#     a=int(input())
  
#     try:
#         result=10/a
#         print(result)
#     except ZeroDivisionError:
#         print ("zero division")
# except Exception:
#     print("Error occured")

# reraising
try:
    try:
        raise ValueError("something went wrong")
    except ValueError as e:
        print(e)
        raise      #re-raise
except ValueError as e:
    print("outter error:",e)
