def filter_notification(notifications):
    res=[]
    last_seen={}
    for note,time in notifications:
        if note not in last_seen or time-last_seen[note]>10:
            res.append(note)
            last_seen[note]=time
    return res
n=int(input("Enter no. of notifications : "))
notifications=[]
for i in range(n):
    name=input(f"\nEnter notification {i+1} name : ")
    time=int(input(f"Enter time for '{name}' : "))
    notifications.append((name,time))
filtered=filter_notification(notifications)
print("\nFiltered notifications: ")
print(filtered)