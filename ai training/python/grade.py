print("Enter the mark for 5 subjects:")
sum=0
for i in range(5):
    mark = int(input("Enter mark for subject {}: ".format(i+1)))
    sum+=mark
avg=sum/5


match avg:
    case i if avg>90:
        print("Grade: A")

    case i if avg>80:
        print("Grade: B")
    case i if avg>70:
        print("Grade: C")
    case i if avg>60:
        print("Grade: D")
    case _:
        print("Grade: F")
