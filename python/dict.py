d1={}
d2=dict(a=1,b=2)
print(type(d1))
print(d2)
d2=[("a",12),("b",31)]
print(dict(d2))
k1=["id","name","city"]
k2=[1,"priya","chennai"]
d4=dict.fromkeys(k1,None)
d5=dict(zip(k1,k2))
print(d4)
print(d5)
k1=["a","b"]
d=dict.fromkeys(k1,[])
d["a"].append(1)
print(d) #{'a': [1], 'b': [1]}
#because we passed only one list for both keys
d={k:[] for k in k1} #comprehension
d["a"].append(1) 
print(d) #{'a': [1], 'b': []}
p1={"name":"Priya","city":"chennai"}
print(p1["name"])
print(p1.get("name"))
print(p1.get("name","city")) #get only one value but dont show errror
p1.update({"ph":13})
p1.update(ph=14,r1=679)
p1.update([("g1",679)])
print(p1)
print(p1.items())
print(p1.keys())
print(p1.values())
p1.pop("g1")
p1.popitem() #delete last inserted key value pair



stack={}
stack["f1"]=1
stack["f2"]=2
stack["f3"]=3
stack["f4"]=4
stack["f5"]=5
while stack:
    key,value=stack.popitem()
    print(f"popped:{key}->{value}")

from collections import defaultdict
c1=defaultdict(str)
c1["apple"] +="ap"
c1["banana"] +="ba"
print(c1)
print(c1["grapes"]) #if int 0 if str ''
print(c1)

#to access nested dict print(student(["marks"]["math"]))

data={}
data.setdefault("marks",{}).setdefault("math",100)
data["marks"]["math"]+=10
print(data)

orig={"a":1,"b":2,"c":3}
swp={v:k for k,v in orig.items()}
print(swp)