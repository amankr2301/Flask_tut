from flask import Flask , request 
from flask.views import MethodView
from models import ItemModel
from sqlalchemy.exc import SQLAlchemyError
from db import db 
from flask_smorest import abort , Blueprint
from schemas import ItemSchema, ItemUpdateSchema
from flask_jwt_extended import jwt_required , get_jwt


blp = Blueprint("Items" , __name__ , description = "Operations on Items")


@blp.route("/item")

class ItemList(MethodView):  # MethodView allows us to group all HTTP operations (GET, POST, etc.)
    @blp.response(200 , ItemSchema(many=True))
    def get(self):
        return ItemModel.query.all()
    
    @jwt_required()
    @blp.arguments(ItemSchema)
    @blp.response(201 , ItemSchema)
    def post(self , item_data):
        ##item_data = request.get_json()  this is not needed as the first parameter (always the first parameter you can name whatever you want) in the func item_data the json that user sends is passed through itemschema then validated then it gives the method an argument (here item_data can be called by any name)

        new_item = ItemModel(**item_data)  ## passing the data we got through json to the ItemModel

        try:
            db.session.add(new_item)
            db.session.commit()

        except SQLAlchemyError:
            abort(500 , message = "An error occured while inserting the data into db")


        return new_item  

@blp.route("/item/<int:item_id>")
class Item(MethodView):
    @blp.response(200 , ItemSchema)
    def get(self , item_id):
        try:
            item = ItemModel.query.get_or_404(item_id)
            return item ; 
        except KeyError:
            abort(404, message="Item not found")
    @jwt_required()
    def delete(self , item_id):
       jwt = get_jwt()
       if not jwt.get("is_admin"):
           abort(400 , message = "admin privilage required")
           
       item = ItemModel.query.get(item_id)

       db.session.delete(item)
       db.session.commit()

       return {"message" : "Item deleted successfully"}

    @blp.arguments(ItemUpdateSchema)
    @blp.response(200 , ItemSchema)
    def put(self ,item_body,  item_id):

        ##item_body = request.get_json()
        
        item = ItemModel.query.get(item_id)

        if item:
           item.price = item_body["price"]
           item.name = item_body["name"]

        else:
           item = ItemModel(id = item_id , **item_body)   

        db.session.add(item)
        db.session.commit()

        return item     


        

        

