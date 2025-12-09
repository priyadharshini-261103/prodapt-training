# import var1
# print("hello")
# print('welcome')
# # print(10/0)
# x:int=10
# print(x)
# x="hello"
# print(x)
# print(var1.pi)

# # x,y,z=1,2,3
# # x=y=z=10
# # x1=1,2,3,4,5 #tuple
# # a,_,c=(1,2,3)
# # print(_)

# # print(type(x))

# # print(id(x))
# a=10
# b=a
# print(id(a))
# print(id(b)) #same because reference is same

# # x="karthika"
# # x[0]='l'
# # print(x(0))

# x=[1,2,3]
# x[0]=22
# print(x)

# x=input()
# y=input()
# print(x+y) # string concatenation

#fn
# count=10
# def update():
#     count=1
#     count+=1
#     print(count)
# update()
# print(count) #2 10

# count=10
# def update():
#     global count
#     count+=1
#     print(count)
# update()
# print(count) # 11 11

# x=5
# def f1():
#     y=10
#     print(locals())
#     print(globals())
# f1()

# del x #to delete the variable
# a=3
# b=2
# a,b=b,a
# print(a,b) #swapping 

# x,y,z=[1,2,3]
# print(z)
# a,*b=(1,2,3,4,5,6)
# print(a,b)

#local enclosing global builtins
# list=[1,2,3,4,5]
# print(list) # we will shadowing effect 

# x="global"
# def outer():
#     x="enclosing"
#     def inner():
#         x="local"
#         print(x)
#     inner()
# outer()

# val1,val2=10,20
# def fn(n1,n2):
#     n1,n2=n2,n1
#     print(n1,n2)
# fn(val1,val2)   
# print(val1,val2) //call by value

