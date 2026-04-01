# main.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, List

app = FastAPI(title="Sample API", version="1.0.0")

# Pydantic models for request/response validation
class Item(BaseModel):
    id: Optional[int] = None
    name: str
    description: Optional[str] = None
    price: float
    in_stock: bool = True

class User(BaseModel):
    username: str
    email: str
    full_name: Optional[str] = None

# In-memory database (for demo purposes)
items_db = []
users_db = []

# Root endpoint
@app.get("/")
def read_root():
    return {"message": "Welcome to FastAPI!", "status": "running"}

# GET endpoint - retrieve all items
@app.get("/items", response_model=List[Item])
def get_items():
    return items_db

# GET endpoint - retrieve single item by ID
@app.get("/items/{item_id}", response_model=Item)
def get_item(item_id: int):
    for item in items_db:
        if item["id"] == item_id:
            return item
    raise HTTPException(status_code=404, detail="Item not found")

# POST endpoint - create new item
@app.post("/items", response_model=Item, status_code=201)
def create_item(item: Item):
    item_dict = item.dict()
    item_dict["id"] = len(items_db) + 1
    items_db.append(item_dict)
    return item_dict

# PUT endpoint - update existing item
@app.put("/items/{item_id}", response_model=Item)
def update_item(item_id: int, item: Item):
    for idx, existing_item in enumerate(items_db):
        if existing_item["id"] == item_id:
            item_dict = item.dict()
            item_dict["id"] = item_id
            items_db[idx] = item_dict
            return item_dict
    raise HTTPException(status_code=404, detail="Item not found")

# DELETE endpoint - delete item
@app.delete("/items/{item_id}")
def delete_item(item_id: int):
    for idx, item in enumerate(items_db):
        if item["id"] == item_id:
            items_db.pop(idx)
            return {"message": "Item deleted successfully"}
    raise HTTPException(status_code=404, detail="Item not found")

# POST endpoint with query parameters
@app.post("/users", response_model=User, status_code=201)
def create_user(user: User):
    users_db.append(user.dict())
    return user

# GET endpoint with query parameters
@app.get("/search")
def search_items(keyword: str, max_price: Optional[float] = None):
    results = [
        item for item in items_db 
        if keyword.lower() in item["name"].lower()
    ]
    if max_price:
        results = [item for item in results if item["price"] <= max_price]
    return {"results": results, "count": len(results)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)