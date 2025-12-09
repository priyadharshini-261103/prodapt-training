def can_attend_all_classes(schedule):
    def parse_time(t):
        if ':' in t:
            hours, minutes=map(int, t.split(':'))
            return hours+minutes/60
        return float(t)
    normalized=[[parse_time(start),parse_time(end)] for start, end in schedule]
    normalized.sort(key=lambda x:x[0])
    for i in range(1,len(normalized)):
        if normalized[i][0] < normalized[i-1][1]:
            return False
        return True
n=int(input("Enter number of classes: "))
schedules=[]
for i in range(n):
    start=input(f"Enter start time for class {i+1} : ")
    end=input(f"Enter end time for class {i+1} : ")
    schedules.append([start,end])
    result=can_attend_all_classes(schedules)
    print("an attend all classes? ",result)
