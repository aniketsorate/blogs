from flask import Flask
from flask import jsonify, request
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_migrate import Migrate

app = Flask(__name__)
app.config.from_object("config.Config")
db = SQLAlchemy(app)
jwt = JWTManager(app)
migrate = Migrate(app, db)


@app.cli.command("create_db")
def create_db():
    db.create_all()
    print("Database created successfully!")


import routes