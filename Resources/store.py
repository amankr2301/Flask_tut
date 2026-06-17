import uuid 
from flask import Flask , request
from flask.views import MethodView
from sqlalchemy.exc import SQLAlchemyError , IntegrityError
from db import db
from models import StoreModel
from flask_smorest import abort , Blueprint 
from schemas import StoreSchema


## A Blueprint in flask-smorest is used to divide api into multiple segments 

blp = Blueprint("stores" , __name__ , description = "Operations on stores")

## now using flask-methodview we can create a class whose methods route to specific endpoints 

@blp.route("/store/<string:store_id>")  ## This conncets flask-smorest to flask method view so when we give a get request it runs the get method and when delete the delete method 
class Store(MethodView):
    @blp.response(200 , StoreSchema)
    def get(self , store_id):
        store = StoreModel.query.get_or_404(store_id)
        return store

    def delete(self , store_id):
        store = StoreModel.query.get_or_404(store_id)
        db.session.delete(store)
        db.session.commit()
        return {"message" : "Store deleted successfully"}
    
@blp.route("/store")
class StoreList(MethodView):
    @blp.response(200 , StoreSchema(many = True))
    def get(self):
        # many=True tells Marshmallow to iterate over the list of database objects and serialize each one into JSON.
        return StoreModel.query.all() 
    @blp.arguments(StoreSchema)
    @blp.response(201, StoreSchema)
    def post(self, request_data):
        new_store = StoreModel(**request_data)
        
        try:
            db.session.add(new_store)
            db.session.commit()  
        except IntegrityError: # Specific error for unique constraint violations
            abort(400, message="A store with that name already exists.")
        except SQLAlchemyError:
            abort(500, message="An error occurred while inserting the data.")

        return new_store




    


