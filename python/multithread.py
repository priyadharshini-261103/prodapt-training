import threading
import time
# def worker(name):
#     print(f"{name} started")
#     time.sleep(2)
#     print(f"{name} finished")
# t1=threading.Thread(target=worker,args=("t1",))
# t2=threading.Thread(target=worker,args=("t2",))
# t1.start()
# # time.sleep(1)
# t2.start()

# t1.join()
# t2.join()
class work(threading.Thread):
    def __init__(self,name):
        super().__init__(name=name)
        self.name=name

    def run(self):
        print(f"{self.name} started")
        time.sleep(2)
        print(f"{self.name} finished")
t1=work("thread-1")
t2=work("thread-2")

t1.start()
t2.start()
t1.join()
t2.join()

