f1=open("exp.txt",'r')
# print(f1.read()) #reads complete file
# output : welcome
# hiii helloooooo
# new line
# print(f1.readlines())
# ['welcome\n', 'hiii helloooooo\n', 'new line']
# print(f1.readline()) #single line is read
# print(f1.readline())
# f1.seek(0) #moves pointer to starting position firstchar 
# print(f1.readline())
# print(f1.read(3)) #reads first n char
# print(f1.readlines(3)) #If you provide a sizehint argument (an integer), it tries to read enough lines so that the total bytes read is at least that number (or more).
# It will always read full lines, never cutting a line in half.
# If no sizehint is provided, it reads all lines until EOF.

# f1.seek(0)
# print(f1.readlines(20)) 

#for reading n lines 
# with open("exp.txt") as f1:
#     f2=f1.readlines()[:3]
#     for i in f2:
#         print(i.strip())
#efficient way is 
# with open("exp.txt","r") as f:
#     for i,line in enumerate(f):
#         if i<3:
#             print(line.strip())
#         else:
#             break

# with open("exp.txt","r") as f:
#     l1=f.readlines()
#     print(l1[4].strip()) #return 4th line starting from 0 index

# with open("exp.txt","r") as f:
#     lines=f.readlines()
#     for line in lines[1:5]: #read between lines 
#         print(line.strip())

# to make it more efficient 

# with open("exp.txt","r") as f:
#     for i,line in enumerate(f):
#         if 1<=i<=3:
#             print(line.strip())
       

# another way
from itertools import islice
with open("exp.txt","r") as f:
    for line in islice(f,1,5):
        print(line.strip())
