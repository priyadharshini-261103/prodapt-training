from fastapi import FastAPI,Body
from pydantic import BaseModel,Field
app = FastAPI()
 
items = {"1": {"name": "Book"}, "2": {"name": "Pen"}}
 
@app.get("/items/{item_id}")
def get_item(item_id: str):
    return items.get(item_id, {"error": "Item not found"})
 
 
@app.post("/items_raw/")
def c1(data:dict=Body(...)):
    name=data.get("name")
    city=data.get("city")
    return {"msg": f"values {name} added with {city}"}
class Person(BaseModel):
    name:str =Field(...,title="name",max_length=10)
    city:str =Field(...,title="name",max_length=10)
    phone:float =Field(..., gt=0, description="sorry")
 
p1={}
@app.post("/p1/{id}")
def method1(id:int,person:Person):
    p1[id]=person
    return {"id":id,"values":person}
 
 
class Author(BaseModel):
    Name:str
    Book:str
 
class Book(BaseModel):
    Name:str
    price:int
    Author:Author    
 
@app.post("/book/")
def m1(book:Book):
    return {"details":book}