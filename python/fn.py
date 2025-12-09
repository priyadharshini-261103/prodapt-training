# def fun(a,b):
#     return a+b
# print(fun(10,2))
# print("a","b")
# print(10,12.5)
# print(10.5,12.5)
#op 12
# a b
# 10 12.5
# 10.5 12.5

# def fun1(a):
#     return a
# # print(fun1(15)) #15
# # print(fun1()) #10

# def fun1(n1,a=5):
#     return a
# print(fun1(15)) #it is overridden so only the ;last def fn is considered 

# def info(name,city):
#     return f"{name} and {city}"
# print(info(city="chennai",name="priya"))

# def num(*n1):       
#     return sum(n1)
# print(num(1,2,3,4))
# def info1(**details): #for hey pair->**
#     for k,v in details.items():
#         print(f"{k}:{v}")
# print(info1(name="priya",city="chennai",id=101))

# def cal(a,b):
#     return a+b, a-b, a*b, a/b
# print(cal(2,5))

#lambda fn or anonymous fn

# n1=[1,2,3,4,5,6,11,7]
# # n1.sort(key=lambda x : x**2  ) #sorting is only done lambda fn is not done coz priority is given to sort fn
# n1=list(map(lambda x: x**2,n1))
# sqr=lambda x,y: x**y
# print(sqr(8,5))
# print(n1)

# msg=lambda :"welcome"
# print(msg())

# even=lambda x:"even" if x%2==0 else "odd"
# print(even(9))

def outer():
    def inner():
        print("in")
    inner()
outer()
def n1():
    return lambda:"welcome"
print(n1()())