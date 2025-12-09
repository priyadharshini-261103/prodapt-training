#numeric 
# a=123456789012345123456781234567823456789934567890
# print(a)
# x=3.0
# y=x
# print(y)
# print(x)
# print(float(8))
# z=2.5e2
# print(z)
# print(0.1+0.2) #0.30000000000000004  #binary floating point representation
# x=0.1
# y=0.2
# print(round((x+y),1))
# print(((x+y)==0.3)) # falso

# x=5
# print(id(x))
# x+=1
# print(id(x)) #diff id

# class std:
#     def __init__(self,n1):
#         self.n1=n1
# n2=std("Ani")
# print(type(n2))

# z=3+4j
# print(z.imag)
# print(z.real)
# print(z)

# x1=[1,2,3,4,5]
# x1[0]=10
# x1[10]=11 #error 
# x1.append(12)
# x1.insert(1,12)
# print(x1)
# x2=[[1,2,3],(1,2),{1,2,3}]
# print(x2)
#slicing
# x1=[1,2,3,4,5,6,7,8,9,10]
# print(x1[0:len(x1):2])
# print(x1[:4])
# print(x1[3::2])
# print(x1[::-1])
# print(x1[:-1])
# print(x1[-1])
# print(x1[-3:-1])

# x2=[[1,2,3],[4,5,6,[31,32,43,[90,99]]]]
# print(x2[1][3][3][1])
x1=[1,2,3,4,5]
x1.append(99)
x2=[3,9,8,7]
x1.append(x2) #[1, 2, 3, 4, 5, 99, [3, 9, 8, 7]]
x1.extend(x2) #[1, 2, 3, 4, 5, 99, [3, 9, 8, 7], 3, 9, 8, 7]
print(x1)
x1.pop() #remove last Value
x1.remove(3) #first occurance is only removed
print(x1.count(3))
x1.sort(reverse=True)
x3=x1.sorted(x1)
x1.reverse() #inplace reverse
n1=["karthika","anitha","monika"]
print(max(n1,key=len))

#tuples are immutable
a=()
print(type(a))


