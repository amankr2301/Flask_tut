import uuid 
from flask import Flask , request 
from flask_smorest import abort 
from db import stores , items 

app = Flask(__name__)

# ==================== STORE ENDPOINTS ====================

@app.get("/store")
def get_stores():
    return {"Stores" : list(stores.values())}

@app.post("/store")
def create_store():
    request_data = request.get_json()
    if ("name" not in request_data):
        abort(400, message="Please Provide the name for the store in the JSON Payload.") 

    for store in stores.values():
        if (request_data["name"] == store["name"]): 
            abort(400, message="Bad request. Store already exists.")
            
    store_id = uuid.uuid4().hex
    new_store = {**request_data , "id": store_id}
    stores[store_id] = new_store 
    return new_store , 201

@app.get("/store/<string:store_id>")
def get_store(store_id):
    try:
        return stores[store_id]
    except KeyError:
        abort(404, message=f"Store with store_id {store_id} not found")

# ==================== ITEM ENDPOINTS ====================

@app.get("/item")
def get_all_items():
    return {"Items" : list(items.values())}

@app.post("/item") 
def create_item():
    item_data = request.get_json()
    if (
        "price" not in item_data 
        or "name" not in item_data
        or "store_id" not in item_data 
    ):
        abort(400, message="Bad request. Please ensure 'price', 'store_id' and 'name' are included in the JSON payload.")

    for item in items.values():
        if (item_data["name"] == item["name"] and item["store_id"] == item_data["store_id"]):
            abort(400, message="Item already exists.")

    if item_data["store_id"] not in stores:
        abort(404, message="Store not found") 

    item_id = uuid.uuid4().hex
    new_item = {**item_data , "id":item_id} 
    items[item_id] = new_item 
    return new_item , 201 

@app.get("/item/<string:item_id>") 
def get_item(item_id):
    try:
        return items[item_id]
    except KeyError:
       abort(404, message="Item not found")

@app.delete("/item/<string:item_id>") 
def delete_item(item_id):
    try:
        del items[item_id]
        return {"message": "Item deleted successfully"} , 200
    except KeyError:
        abort (404 , message = "Item not found")

@app.put("/item/<string:item_id>") 
def update_item(item_id):
    if item_id not in items:
        abort(404, message="Item not found")
        
    item_body = request.get_json()
    target_item = items[item_id]
    
    if "name" in item_body:
        target_item["name"] = item_body["name"]
    if "price" in item_body:
        target_item["price"] = item_body["price"]

    if not "name" in item_body and not "price" in item_body:
        abort(400, message="Please provide valid data to be updated.")

    return {"message" : "Item updated successfully"}