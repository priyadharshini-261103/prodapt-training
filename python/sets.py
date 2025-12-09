# # #sets
# # s1={1,'a'}
# # print(type(s1))
# # s2=set([1,2,3,4,5])
# # print(s1,s2)
# # s3=set(range(10))
# # print(s3)
# # # s4={1,"a",True,(1,2,3,4),[1,2,3,4]} #we cannot have list inside set
# # # print(s4)
# # s4={1,"a",True,(1,2,3,4)}
# # print(s4) #{(1, 2, 3, 4), 1, 'a'}
# # s5={True,1,False,0}
# # print(s5) #{False, True}
# # #in s4 firat it takes 1 and then after seeing true which value is one so it skips
# # # but in s5 exaample first true is taken in so it skips 1 and after it takes false so it skips 0 
# # #but while printing it uses hash order so it may print anything first in anyorder like true false or false true

# # #float merge
# # s={1,1.0,2,2.0}
# # print(s) #{1, 2} because hash of 1 == hash of 1.0
# # s={1,1.0,2.0,2}
# # print(s) #{1, 2.0}
# # s={1,1.5}
# # print(s) #{1, 1.5}
# # s={(1,),(1.0,)}
# # print(s) #{(1,)}
# # s={(1),(1.0)}
# # print(s) #{1}
# # s={(1),(1.0,)}
# # print(s) #{1, (1.0,)}
# # s={0,-0}
# # print(s) #{0}
# # s1={1,1+0j}
# # print(s1) #{1}


# # # s1.add(1,2,3,4,5) #cannot add multiple values but we can add using tuples
# # s1.add((1,2,3,4,5)) # add only one values or one tuple inside set
# # s1.update([11,12,13,15,16],{12,14,19})
# # print(s1)
# # s1.pop() #remove random value
# # s1.clear() #clear entire set

# s1={1,2,3,4,5}
# s2={6,7,8,9,0}
# print(s1 | s2) #union
# print(s1.union(s2)) #union
# print(s1.intersection(s2))#intersection
# print(s1 & s2)#intersection
# print(s1-s2)
# print(s1.difference(s2))
# print(s1.symmetric_difference(s2))
# print(s1.issubset(s2)) #this set has elements all of another set
# print(s2.isdisjoint(s1)) #no common element
# print(s1.issuperset(s2)) #both set are same

fsl=frozenset((1,2,3,4,5)) #we cannot modify it like insert or delete
#ut we can perform union intersection those and all 
#also we can comare it with normal set and frozen set 
# no changes can be done with frozen set it remains unchanged
print(fsl)
a={frozenset((9,8)),frozenset((1,2))}
print(a) #{frozenset({8, 9}), frozenset({1, 2})}
print(set("priya")) #{'a', 'r', 'y', 'i', 'p'}
l1=[1,2]
print(id(l1))
fs=frozenset([id(l1)])
print(fs) #TypeError: 'builtin_function_or_method' object is not subscriptable
l1.append(55)
print(fs)
print(id(l1))

s1={1,2,3,4}
s1.remove(5) #it shows error if element is not present
s1.discard(5) #it dont show error when value is not present