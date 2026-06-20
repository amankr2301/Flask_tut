from flask.views import MethodView
from flask_smorest import abort , Blueprint
from passlib.hash import pbkdf2_sha256
from flask_jwt_extended import create_access_token , get_jwt , jwt_required



from db import db 
from models import UserModel
from schemas import UserSchema
from sqlalchemy.exc import SQLAlchemyError , IntegrityError
from blocklist import blocklist


blp = Blueprint("Users" , "users" , description = "Operation on users")


@blp.route("/register")
class UserRegister(MethodView):
    @blp.arguments(UserSchema)
    def post(self , user_data):
        new_user = UserModel(
            username = user_data["username"] , 
            password = pbkdf2_sha256.hash(user_data["password"])
        )

        try:
            db.session.add(new_user)
            db.session.commit()
        except IntegrityError:
            abort(500 , message = "A user with the username already exists.")
                    
        except SQLAlchemyError:
            abort(500  , message = "An error occured while registring the user")

        return {"message" : "User created successfully"} , 201
    
@blp.route("/user/<int:user_id>")
class User(MethodView):
    @blp.response(200 , UserSchema)
    def get(self , user_id):
        user = UserModel.query.get_or_404(user_id)
        return user

    def delete(self , user_id):
        user = UserModel.query.get_or_404(user_id)

        db.session.delete(user)
        db.session.commit()

        return {"message" : "user deleted successfully" } , 200


@blp.route("/login")
class UserLogin(MethodView):
    @blp.arguments(UserSchema)
    def post(self , user_data):
        user = UserModel.query.filter(
            UserModel.username == user_data["username"]
        ).first()

        if user and pbkdf2_sha256.verify(user_data["password"] , user.password):
            access_token = create_access_token(identity=str(user.id))

            return {"access token" : access_token}
        
        abort(404 , message = "Invalid credentials.")


@blp.route("/logout")
class UserLogOut(MethodView):
    @jwt_required()
    def post(self):
        jti = get_jwt().get("jt")
        blocklist.add(jti)

        return {"message" : "Logged out successfully"}

    

        

