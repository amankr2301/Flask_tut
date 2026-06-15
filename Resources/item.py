import uuid 
from flask import Flask , request 
from flask.views import MethodView
from flask_smorest import abort , Blueprint
from schemas import ItemSchema , ItemUpdateSchema
from db import items , stores

blp = Blueprint("Items" , __name__ , description = "Operations on Items")


@blp.route("/item")
class ItemList(MethodView):
    def get(self):
        return {"Items" : list(items.values())}
    
    @blp.arguments(ItemSchema)
    def post(self , item_data):
        ##item_data = request.get_json()  this is not needed as the second parameter in the func item_data the json that user sends is passed through itemschema then validated then it gives the method an argument (here item_data can be called by any name)

        for item in items.values():
            if (item_data["name"] == item["name"] and item["store_id"] == item_data["store_id"]):
                abort(400, message="Item already exists.")

        if item_data["store_id"] not in stores:
            abort(404, message="Store not found") 

        item_id = uuid.uuid4().hex
        new_item = {**item_data , "id":item_id} 
        items[item_id] = new_item 
        return new_item , 201 

@blp.route("/item/<string:item_id>")
class Item(MethodView):
    def get(self , item_id):
        try:
            return items[item_id]
        except KeyError:
            abort(404, message="Item not found")

    def delete(self , item_id):
        try:
            del items[item_id]
            return {"message": "Item deleted successfully"} , 200
        except KeyError:
            abort (404 , message = "Item not found")
    @blp.arguments(ItemUpdateSchema)
    def put(self ,item_body,  item_id):

        ##item_body = request.get_json()
        target_item = items[item_id]

        if item_id not in items:
            abort(404, message="Item not found")
         
        if "name" in item_body:
            target_item["name"] = item_body["name"]
        if "price" in item_body:
            target_item["price"] = item_body["price"]

        return {"message" : "Item updated successfully"}

