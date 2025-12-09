text="apple"
print(text.upper())
s=" python is easy to learn   "
print(s.strip())
print(s.replace("python","java"))
print(s.split())
print(s.find("python"))
print(r"c:\home")
n1="priya"
n2="chennai"
id=2
print(f"i am {n1}, from {n2} with id {id+1}")
print("my nme is %s"%(n1))
text="hello 🌍"
encode=text.encode("utf-8")
print(encode)
decode=(encode.decode("utf-8"))
print(decode)

2="python123"
print(s.isalpha())
print(s.isdigit())
print(s.isalnum())
print(s.startswith("py"))
print(s.endswith('on'))

import re
t1="priya"
t2="pri"
res=re.match(t2,t1)
print(res)
print(res.group() if res else "sorry")
txt="hii i am"
pattern="am"
res=re.search(pattern,txt)

t2="cat is a pet animal"
p1=r"cat"
print(re.findall(p1,t2))
text="cats bat mat rat"
pattern =r"\b\w{3}\b"
for match in re.finditer(pattern,text):
    print(match.group(),"at pos",match.span())

a="i like java coding"
p="java"
print(re.sub(p,"python",a))
pattern=r"^[a-zA-Z0-9,_%+-]+@[a-zA-Z0-9,+]+\.[a-z]{2,}$"
e1="Priya@gmail.com"
if re.match(pattern,e1):
    print("valid")
else:
    print("invalid")

import mod as m1
from mod import add
print(m1.add(9,9))
