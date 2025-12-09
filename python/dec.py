def mydec(func): #using fn as an argument
    def data():
        print("start")
        func()
        print("end")
    return data
@mydec
def demo():
    print("calling")

demo()