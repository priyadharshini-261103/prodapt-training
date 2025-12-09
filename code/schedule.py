def create_schedule(meds, tot_hrs=24):
    schedule={}
    for med, interval in meds.items():
        times=list(range(0,tot_hrs,interval))
        schedule[med]=times
    return schedule
n=int(input("Enter no. of medications: "))
meds={}
for i in range(n):
    name=input(f"\nEnter medication {i+1} name : ")
    interval=int(input(f"Enter time interval (in hrs) for {name} : "))
    meds[name]=interval
schedule=create_schedule(meds)
print("\nMedication schedule for 24 hrs : ")
for med,times in schedule.items():
    print(f"{med}: {times}")
    