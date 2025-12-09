# import sys
# sys.setrecursionlimit(200)
# print(sys.getrecursionlimit())

#direct rec
# def fact(n):
#     if n==0 or n==1:
#         return 1
#     else:
#         return n*fact(n-1)
# print(fact(5))

#indirect rec
# def even(n):
#     if n==0:
#         return True
#     else:
#         return odd(n-1)
# def odd(n):
#     if n==0:
#         return False
#     else:
#         return even(n-1)
# print(even(4))


#tail rec
def fact(n,acc=1):    #(5,1) (4,5) (3,20) (2,60) (1,120)
    if n==0 or n==1:
        return acc
    return fact(n-1,n*acc) #(4,5) (3,20) (2,60) (1,120)
print(fact(5))

#non-tail rec
def fact(n):
    if n==0 or n==1:
        return 1
    return n*fact(n-1)
print(fact(5))

# mutual rec
def is_even(n):
    if n==0:
        return True
    return is_odd(n-1)
def is_odd(n):
    if n==0:
        return False
    return is_even(n-1)
print(is_even(10))
print(is_odd(7))

#lambda fn
# fact = lambda n:1 if n==0 else n* fact(n-1)
# fn inside fn lambda
# fact=(lambda f: (lambda n:1 if n==0 else n*f(f,n-1)))(

#     lambda f, n:1 if n==0 else n*f(f,n-1)
# )



























