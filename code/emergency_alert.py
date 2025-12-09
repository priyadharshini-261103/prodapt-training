def triggered(value,range):
    low,high=range
    return value<low or value>high
low=int(input("Enter safe range min value: "))
high=int(input("Enter safe range max value: "))
range=[low,high]
n=int(input("Enter no. of vital readings to check: "))
for i in range(n):
    value= int(input(f"Enter vital reading {i+1} : "))
    alert=triggered(value,range)
    print("Alert Triggered : ",alert)

