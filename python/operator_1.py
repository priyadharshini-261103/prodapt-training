# print(1//2) #0
# print(2**3)#8
# print((1==1)or(1==1))#true
# print(not(5>2)) #false
# print(5<<1) #10

def opt1():
    print("A")
def opt2():
    print("B")
def opt3():
    print("C")

#in, not in

# switch ={
#     "A":opt1,
#     "B":opt2,
#     "C":opt3
# }
# c1="C"
# # switch.get("A")()
# switch.get(c1 ,lambda:print("sorry wrong choice"))()

# c1='b'
# match c1:
#     case "a":
#         print("i am at a")
#     case "b":
#         print("i am at b")
#     case _:
#         print("sorry")

#:= assignment expression
# if(n :=len([1,2,3,4,5]))>4:
#     print(f"the len {n} items")
# print(n) #because of this n is not a temp variable it can be even used outside cond