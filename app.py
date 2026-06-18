import secrets 
import os
from flask import Flask
from flask_smorest import Api
from flask_jwt_extended import JWTManager 


from db import db 
import models 
from Resources.item import blp as Itemblueprint
from Resources.store import blp as Storeblueprint
from Resources.tags import blp as TagBlueprint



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

    with app.app_context():
        db.create_all() # This creates the tables!

    api.register_blueprint(Itemblueprint)
    api.register_blueprint(Storeblueprint)
    api.register_blueprint(TagBlueprint)


    return app

