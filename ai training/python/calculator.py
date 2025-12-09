while True:
    print('''
    Welcome to the Calculator!
    Please choose an operation:
    1. Addition
    2. Subtraction
    3. Multiplication
    4. Division
    ''')
    a=int(input("Enter your choice: "))
    x=int(input("Enter the first number: "))
    y=int(input("Enter the second number: "))


    match a:
        case 1:
            print("addition result:", x + y)
        case 2:
            print("subtraction result:", x - y)
        case 3:
            print("multiplication result:", x * y)
        case 4:
            print("division result:", x / y)
    
    z=input("Do you want to continue (y/n): ")
    if(z=='n'):
        break
    else:
        continue