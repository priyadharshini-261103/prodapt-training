# with open("exp1.txt","a") as f:
#     f.write("welcome to python files" \
#             "hello" \
#                 "new line") #creates and write in same line
# lines=["1st line","2nd line","3rd line"]
# with open("exp1.txt","w") as f:
#         f.writelines(lines) #writes in new line for each entity
# data=b"example for binary"
# with open("bin1.bin","wb") as f:
#       f.write(data)
with open("unicode.txt","w",encoding="utf-8") as f:
      f.write("hello world")
d1=bytes([1,2,3,4,5,777])
with open("binary.bin","wb") as f:
      f.write(d1)

with open("img.png","rb") as f:
      cont=f.read()
      print(type(cont))
      