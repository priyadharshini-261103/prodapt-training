from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional
app = FastAPI()
 
class Item(BaseModel):
    name:Optional[str] =None
    price: Optional[float]=None
    quantity: Optional[int]=None
 
# sample data
items = {
    1: {"name": "Book", "price": 200.0, "quantity": 10},
    2: {"name": "Pen", "price": 20.0, "quantity": 50},
}
# ------------------ GET ALL ITEMS ------------------
@app.get("/items")
def get_all_items():
    return {"all_items": items}
 
# ------------------ GET ITEM BY ID ------------------
@app.get("/items/{item_id}")
def get_item(item_id: int):
    if item_id in items:
        return {"item_id": item_id, "item_details": items[item_id]}
    else:
        return {"error": "Item not found"}
@app.put("/items/{item_id}")
def update_item(item_id: int, item: Item):
    if item_id in items:
        # Replace the existing item completely
        items[item_id] = item.model_dump()
        return {"msg": "Item updated successfully", "item": items[item_id]}
    else:
        return {"error": "Item not found"}    
@app.patch("/items/{item_id}")
def patch_item(item_id: int, item: Item):
    if item_id not in items:
        return {"error": "Item not found"}
   
    # Update only the provided fields
    update_data = item.model_dump(exclude_unset=True)
    items[item_id].update(update_data)
   
    return {"msg": "Item partially updated", "item": items[item_id]}
@app.put("/update/{itemid}")
def update(itemid: int, item:Item):
    if itemid in items:
        temp=items[itemid]
        update_data= item.dict(exclude_unset=True)  
        temp.update(update_data)  
        items[itemid]=temp
         
        return {"msg": "item updated", "item": items[itemid]}
    else:
        return {"error": "item not found"}
@app.delete("/items/{item_id}")
def delete_item(item_id: int):
    if item_id not in items:
        return {"error": f"Item with ID {item_id} not found"}
   
    # Remove the item
    deleted_item = items.pop(item_id)
    return {
        "message": f"Item {item_id} deleted successfully",
        "deleted_item": deleted_item
    }
 