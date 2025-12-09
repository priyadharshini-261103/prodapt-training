from itertools import combinations
def group_by_interest(students):
    res=[]
    for s1,s2 in combinations(students.key(),2):
        common=set(students[s1]) & set(students[s2])
        if len(common)>=2:
            res.append((s1,s2))
    return res
n=int(input("enter no. of students: "))
students={}
for i in range(n):
    name=input(f"\nEnter name of student {i+1}: ")
    interest_input=input(f"Enter interests of {name} (comma-pereated): ")
    interests=[item.strip() for item in interest_input.split(',')]
    students[name]=interests
groups=group_by_interest(students)
if groups:
    print("/nStudent pairswith atleast 2 common interests: ")
    for pair in groups:
        print(pair)
else:
    print("No student pairs have common interests")