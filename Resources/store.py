import uuid 
from flask import Flask , request
from flask.views import MethodView
from flask_smorest import abort , Blueprint 
from schemas import StoreSchema
from db import stores 

## A Blueprint in flask-smorest is used to divide api into multiple segments 

blp = Blueprint("stores" , __name__ , description = "Operations on stores")

## now using flask-methodview we can create a class whose methods route to specific endpoints 

@blp.route("/store/<string:store_id>")  ## This conncets flask-smorest to flask method view so when we give a get request it runs the get method and when delete the delete method 
class Store(MethodView):
    def get(self , store_id):
        try:
            return stores[store_id]
        except KeyError:
            abort(404 , message = "store not found")

    def delete(self , store_id):
        try:
            del stores[store_id]
            return {"message" : "store deleted successfully"}
        except KeyError:
            abort(404 , message = "Store not found")
         
@blp.route("/store")
class StoreList(MethodView):
    def get(self):
        return {"Stores" : list(stores.values())}
    @blp.arguments(StoreSchema)
    def post(self , request_data):
        ##request_data = request.get_json()
        for store in stores.values():
            if (request_data["name"] == store["name"]): 
                abort(400, message="Bad request. Store already exists.")
                
        store_id = uuid.uuid4().hex
        new_store = {**request_data , "id": store_id}
        stores[store_id] = new_store 
        return new_store , 201





    


