# def cnt(n):
#     while n>0:
#         yield n #it pauses wheras return ends 
#         n -=1
#     return "end" #doesnt print because the generator yields
# g=cnt(3)
# try:
#     while True:
#         print(next(g))
# except StopIteration as e:
#     print(e.value) #now it return when generator ends

def num():
    yield 1
    yield 2
    yield 3
    return "done"
    yield 4
g1=num()
# print(next(g1))
# print(next(g1))
# print(next(g1))
# print(next(g1))
try:
    while True:
        print(next(g1))
except StopIteration as e:
    print(e.value) #now it return when generator ends

