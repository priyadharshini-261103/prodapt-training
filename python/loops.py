# count=1
# while count <=5:
#     print(count)
#     count+=1
# i=0
# while i<5:
#     pass
#     i+=1


# while True:
#     n1=int(input("enter the value"))
#     if n1==0:
#         break
#     print("num",n1)
# cnt=0
# while not cnt >5:
#     print(cnt)
#     cnt+=1
# l1=[1,2,3,4,5]
# for i in l1:
#     print(i)

# for j in "karthika":
#     print(j)
# data=[1,2,3,4,5]
# for x in range(1,11):
#     if x in data:
#         print(f"{x} is in list")
# person={"name":"Alice","age":25}
# for k,v in person.items():
#     print(k,v)
# valid_ids={101,102,103}
# for i in range(100,106):
#     if i in valid_ids:
#         print(f"ID {i} is valid")

# for i in range(10,0,-1):
#     print(i)
# for i in range(10,0,-2):
#     print(i)

# for i in reversed(range(1,6)):
#     print(i)

# num=[10,20,30,40]
# for i in range(0,len(num),2):
#     print(num[i])

# for i in range(0,10**6,250):
#     print(i)

# nums=[10,20,30]
# for i,v in enumerate(nums,start=1):
#     print(i,v)
# print(nums[2])

# n1=iter(nums)
# print(next(n1))
# print(next(n1))
# print(next(n1))

# students=["alice","bob","charlie","David"]
# marks=[10,20,30,40]
# for indx,name in enumerate(students,start=1):
#     print(f"{indx}.{name}")
# for n,m in zip(students,marks):
#     print(f"{n}:{m}")
# m1=list(map(lambda m : m+5 ,marks))
# print(m1)
# m2=list(filter(lambda m:m>25,m1))
# print(m2)

# from itertools import cycle
# colors=["red","green","blue"]
# c=0
# for color in cycle(colors):////////-
#     print(color)
#     c+=1
#     if c==10:
#         break

# from itertools import repeat
# for i in repeat("karthika",10):
#     print(i)

from itertools import product
for x,y in product([1,2],['a','b']):
    print(x,y)
from itertools import chain
for val in chain([1,2],['a','b'],[1,2,3,4,5]):
    print(val)                                                                                                                                                                                                                                                                        