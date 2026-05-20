from app import app, db
from flask import jsonify, request
from model import Post, User  
from werkzeug.exceptions import BadRequest
from flask_jwt_extended import get_jwt_identity, jwt_required

@app.get("/")
def home():
    return jsonify({"message": "Welcome to the home page!"})

@app.post("/v1/register")
def register():
    data = request.get_json()

    if not data:
        return jsonify({"error": "Invalid input"}), 400
    username = data.get("username")
    email = data.get("email")
    password = data.get("password")
    if not username or not email or not password:
        return jsonify({"error": "Missing required fields"}), 400
    user = User(username = username, email = email)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    return jsonify({"message": "User registered successfully!"}), 201



@app.post("/v1/login")
def login():
    data = request.get_json()
    if not data:
        raise BadRequest("Invalid input")
    username = data.get("username")
    password = data.get("password")

    access_token = User.authenticate(username, password)
    if not access_token:
        return BadRequest("Invalid username and password")
    return jsonify({"access_token": access_token}), 200


@app.post("/v1/posts")
@jwt_required()
def create_post():
    user_id = get_jwt_identity()
    data = request.get_json()
    title = data.get("title")
    content = data.get("content")
    if not title or not content:
        raise BadRequest("Missing required fields")
    post = Post(title = title, content = content, author_id = int(user_id))
    db.session.add(post)
    db.session.commit() 
    return jsonify({"message": "Post created successfully!"}), 201


@app.get("/v1/posts")
def get_posts():
    posts = Post.query.all()
    return jsonify([post.to_dict() for post in posts]), 200


@app.patch("/v1/posts/<int:post_id>")
@jwt_required() 
def update_post(post_id):
    user_id = get_jwt_identity()
    post = Post.query.get_or_404(post_id)
    if post.author_id != int(user_id):
        return jsonify({"error": "Unauthorized"}), 403
    data = request.get_json()
    title = data.get("title")
    content = data.get("content")
    if title:
        post.title = title
    if content:
        post.content = content
    db.session.commit()
    return jsonify({"message": "Post updated successfully!"}), 200