def optimal_path(p1,p2):
    return abs(p1[0]-p2[0]) + abs(p1[1]-p2[1])
def find_path(doctor,rooms):
    path=[]
    curr=doctor
    rem=rooms.copy()
    while rem:
        next=min(rem,key=lambda room: optimal_path(curr,room))
        path.append(next)
        curr=next
        rem.remove(next)
    return path
x,y=map(int,input("Enter doctor position : ").split())
doctor=(x,y)
n=int(input("Enter no. of rooms: "))
rooms=[]
for i in range(n):
    rx,ry=map(int,input(f"Enter cordinates of room {i+1} : ").split())
    rooms.append(rx,ry)
ans=find_path(doctor,rooms)
print("\nOptimal path is : ")
print(ans)