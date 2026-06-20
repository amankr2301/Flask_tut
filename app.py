import secrets 
import os
from flask import Flask , jsonify
from flask_smorest import Api
from flask_jwt_extended import JWTManager 
from blocklist import blocklist

from db import db 
import models 
from Resources.item import blp as Itemblueprint
from Resources.store import blp as Storeblueprint
from Resources.tags import blp as TagBlueprint
from Resources.user import blp as UserBlueprint 



def create_app(db_uri = None):

    app = Flask(__name__)

    # 1. Error Telemetry Control
    # Tells Flask to show hidden errors from extensions inside your main terminal window.
    # Without this, if an extension crashes, Flask might mask it with a generic 500 error.
    app.config["PROPAGATE_EXCEPTIONS"] = True

    # 2. Documentation Branding
    # Sets the main header text and deployment version tag at the top of your web documentation.
    app.config["API_TITLE"] = "Stores REST API"
    app.config["API_VERSION"] = "v1"

    # 3. OpenAPI Technical Specification Standards
    # Tells the documentation generator to write the backend contract using OpenAPI 3.0.3 standards.
    # The prefix "/" determines where the raw, underlying JSON metadata file will sit.
    app.config["OPENAPI_VERSION"] = "3.0.3"
    app.config["OPENAPI_URL_PREFIX"] = "/"

    # 4. Interactive Browser Route Portal
    # This defines the exact browser URL path you will type to visit the documentation page.
    # For example, typing 'http://127.0.0.1:5000/swagger-ui' will load the user dashboard panel.
    app.config["OPENAPI_SWAGGER_UI_PATH"] = "/swagger-ui"

    # 5. External Stylesheet and Layout Asset Bridges
    # Tells your app where to download the beautiful CSS styles and Javascript structures (via a CDN) 
    # so that the Swagger interactive dashboard displays with proper fonts, buttons, and colors.
    app.config["OPENAPI_SWAGGER_UI_URL"] = "https://cdn.jsdelivr.net/npm/swagger-ui-dist/"

    app.config["SQLALCHEMY_DATABASE_URI"] = db_uri or os.getenv("DATABASE_URL", "sqlite:///data.db")
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    db.init_app(app) 

    api = Api(app)

    app.config["JWT_SECRET_KEY"] = "92775960466016782948921850751269361966"
    jwt = JWTManager(app) ## creating an instance of the jwt manager  


    @jwt.additional_claims_loader
    def add_claims_to_jwt(identity):
        if identity == 1:
            return {"is_admin": True}
        return {"is_admin" : False}

    with app.app_context():
        db.create_all() # This creates the tables!

    @jwt.expired_token_loader
    def expired_token_callback(jwt_header , jwt_payload):
        return jsonify(
            {
            "message" : "The token has expired", "error" : "token expired"
        }) , 401
    
    @jwt.invalid_token_loader
    def invalid_token_callback(error):
        return jsonify({
            "message" : "Signature verification failed" , "error" : "invalid token"
        }) , 401

    @jwt.unauthorized_loader
    def unauthorized_token_callback(error):
        return jsonify({
            "message" : "Request does not contain an access token" , 
            "error" : "Authorization required"
        }) , 401
    
# Unlike the other JWT callbacks (which are only called when a specific error
# occurs), this is an active validation hook. Flask-JWT calls it on every
# successfully decoded token to check whether it has been revoked.

    @jwt.token_in_blocklist_loader
    def check_if_token_in_blocklist(jwt_header , jwt_payload):
        return jwt_payload["jti"] in blocklist  
    

# Called only if token_in_blocklist_loader returns True, similar to how the
# other JWT error callbacks are triggered when their corresponding validation fails.
    
    @jwt.revoked_token_loader
    def revoked_token_callback(jwt_header, jwt_payload):
        return jsonify({
            "description" : "The token has been revoked" , 
            "error" : "Token revoked"
        }) , 401


    api.register_blueprint(Itemblueprint)
    api.register_blueprint(Storeblueprint)
    api.register_blueprint(TagBlueprint)
    api.register_blueprint(UserBlueprint)


    return app

