# # from multiprocessing import Process
# # import os
# # import time
# # def worker(n):
# #     print(f"process {n} started, PID={os.getpid()}")
# #     time.sleep(2)
# #     print(f"Process {n} finished")

# # if __name__ == "__main__":
# #     p1=Process


# #     p1.join()
# #     p2.join()

# import asyncio
# async def fetch_data(n):
#     print(f"task {n} started")
#     await asyncio.sleep(2)
#     print(f"Task {n} finished")

# async def main():
#     t1=[fetch_data(i) for i in range(3)]
#     await asyncio.gather(*t1)

# asyncio.run(main())


# from concurrent.futures import ThreadPoolExecutor
# import time
# def fetch_data(n):
#     print(f"Task {n} started")
#     time.sleep(2)
#     return f"task {n} finished"
# with ThreadPoolExecutor(max_workers=3) as executor:
#     futures=[executor.submit]# from multiprocessing import Process
# # import os
# # import time
# # def worker(n):
# #     print(f"Process {n} started, PID={os.getpid()}")
# #     time.sleep(2)
# #     print(f"Process {n} finished")
 
# # if __name__ == "__main__":
# #     p1=Process(target=worker,args=(1,))    
# #     p2=Process(target=worker,args=(2,))  
# #     p1.start()
# #     p2.start()
 
# #     p1.join()
# #     p2.join()
 
 
# # import asyncio
 
# # async def fetch_data(n):
# #     print(f"Task {n} started")
# #     await asyncio.sleep(2)  # non-blocking
# #     print(f"Task {n} finished")
 
# # async def main():
# #     t1=[fetch_data(i) for i in range(3)]
# #     await asyncio.gather(*t1)
 
 
# # asyncio.run(main())    
 
 
 
 
 
# # from concurrent.futures import ThreadPoolExecutor
# # import time
 
# # def fetch_data(n):
# #     print(f"Task {n} started")
# #     time.sleep(2)
# #     return f"Task {n} result"
 
# # with ThreadPoolExecutor(max_workers=3) as executor:
# #     futures = [executor.submit(fetch_data, i) for i in range(3)]
# #     for f in futures:
# #         print(f.result())
 
# import math, sys
# from concurrent.futures import ProcessPoolExecutor
 
# def compute_factorial(n):
#     return math.factorial(n)
 
# if __name__ == "__main__":
#     sys.set_int_max_str_digits(1000000)  
 
#     with ProcessPoolExecutor() as executor:
#         nums = [10000, 20000, 30000]
#         results = executor.map(compute_factorial, nums)
 
#         for r in results:
#             print(len(str(r)))
 
 
 