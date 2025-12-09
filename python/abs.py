from abc import ABC,abstractmethod
class demo(ABC):
    def __init__(self):
        print("hello")
    @abstractmethod
    def s1(self):
        pass
class demo1(demo):
    def __init__(self):
        super().__init__()
        print("hiiiiii d1")
    def s1(self):
        print("hiii")
d1=demo1()
d1.s1()