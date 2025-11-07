"""
This module takes care of starting the API Server, Loading the DB and Adding the endpoints
"""
import os
from flask import Flask, request, jsonify, url_for
from flask_migrate import Migrate
from flask_swagger import swagger
from flask_cors import CORS
from utils import APIException, generate_sitemap
from admin import setup_admin
from models import db, User, Planet, Character, Favorite

app = Flask(__name__)
app.url_map.strict_slashes = False

db_url = os.getenv("DATABASE_URL")
if db_url is not None:
    app.config['SQLALCHEMY_DATABASE_URI'] = db_url.replace("postgres://", "postgresql://")
else:
    app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:////tmp/test.db"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

MIGRATE = Migrate(app, db)
db.init_app(app)
CORS(app)
setup_admin(app)

@app.errorhandler(APIException)
def handle_invalid_usage(error):
    return jsonify(error.to_dict()), error.status_code

@app.route('/')
def sitemap():
    return generate_sitemap(app)

@app.route('/people', methods=['POST'])
def add_character():
    data = request.get_json()
    if not isinstance(data.get("name"), str) or not isinstance(data.get("gender"), str):   
        return jsonify({"error": "Invalid name or gender"}), 400
    
    exists = Character.query.filter_by(name=data.get("name"), gender= data.get("gender")).first()
    if exists:
        return jsonify({"error": "character is already existing"}), 409
    
    new_character = Character(name=data.get("name"), gender= data.get("gender"))
    
    db.session.add(new_character)
    db.session.commit()
    
    return jsonify({"message": "Character added successfully"}), 201

#GET People

@app.route('/people', methods=['GET'])
def get_all_characters():

    all_characters = Character.query.all()
    if not len(all_characters) > 0:
        return jsonify({"error": "Characters not found"}), 404
    serialized_characters = [character.serialize() for character in all_characters]
    return jsonify(serialized_characters), 200

@app.route('/people/<int:character_id>', methods=['GET'])
def get_one_character(character_id):

    character = Character.query.get(character_id)
    if not character:
        return jsonify({"error": "Character not found"}), 404
    return jsonify(character.serialize()), 200
                
@app.route('/planets', methods=['POST'])
def add_planet():
    data = request.get_json()
    if not isinstance(data.get("name"), str) or not isinstance(data.get("climate"), str): 
        return jsonify({"error": "Invalid name or climate"}), 400
    
    exists = Planet.query.filter_by(name=data.get("name"), climate= data.get("climate")).first()
    if exists:
        return jsonify({"error": "planet is already existing"}), 409
    
    new_planet = Planet(name=data.get("name"), climate= data.get("climate"))
    
    db.session.add(new_planet)
    db.session.commit()
    
    return jsonify({"message": "planet added successfully"}), 201 

# GET PLANETS

@app.route('/planets', methods=['GET'])
def get_all_planets():

    all_planets = Planet.query.all()
    if not len(all_planets) > 0:
        return jsonify({"error": "Planets not found"}), 404
    serialized_planets = [planet.serialize() for planet in all_planets]
    return jsonify(serialized_planets), 200 

@app.route('/planets/<int:planet_id>', methods=['GET'])
def get_one_planet(planet_id):

    planet = Planet.query.get(planet_id)
    if not planet:
        return jsonify({"error": "Planet not found"}), 404
    return jsonify(planet.serialize()), 200

# POST User
@app.route('/users', methods=['POST'])
def add_user():
    data = request.get_json()
    if not isinstance(data.get("email"), str) or not isinstance(data.get("first_name"), str): 
        return jsonify({"error": "Invalid email or first_name"}), 400
    
    exists = User.query.filter_by(email=data.get("email"), first_name= data.get("first_name")).first()
    if exists:
        return jsonify({"error": "user is already existing"}), 409
   
    new_user = User(email=data.get("email"), first_name= data.get("first_name"))
    
    db.session.add(new_user)
    db.session.commit()
    
    return jsonify({"message": "user added successfully"}), 201    

#GET User 

@app.route('/users', methods=['GET'])
def get_all_users():

    all_users = User.query.all()
    if not len(all_users) > 0:
        return jsonify({"error": "Users not found"}), 404
    serialized_users = [user.serialize() for user in all_users]
    return jsonify(serialized_users), 200

# Favorites

# GET /users/<int:user_id>/favorites
@app.route('/users/<int:user_id>/favorites', methods=['GET'])
def get_user_favorites(user_id):
    favorites = Favorite.query.filter_by(user_id=user_id).all()
    if not favorites:
        return jsonify({"error": f"No favorites found for user_id {user_id}"}), 404
    
    serialized_favorites = [fav.serialize() for fav in favorites]
    return jsonify(serialized_favorites), 200

# POST /favorite/planet/<int:user_id>/<int:planet_id>
@app.route('/favorite/planet/<int:user_id>/<int:planet_id>', methods=['POST'])
def add_favorite_planet(user_id, planet_id):
    planet = Planet.query.get(planet_id)
    user = User.query.get(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404 
    if not planet:
        return jsonify({"error": "Planet not found"}), 404
    

    exists = Favorite.query.filter_by(user_id=user_id, planet_id=planet_id).first()
    if exists:
        return jsonify({"error": "Planet already in favorites"}), 409
    

    new_fav = Favorite(user_id=user_id, planet_id=planet_id)
    db.session.add(new_fav)
    db.session.commit()
    return jsonify({"message": f"Planet {planet_id} added to favorites for user {user_id}"}), 201

# POST /favorite/people/<int:user_id>/<int:people_id>
@app.route('/favorite/people/<int:user_id>/<int:people_id>', methods=['POST'])
def add_favorite_people(user_id, people_id):
    character = Character.query.get(people_id)
    user = User.query.get(user_id)
    if not user:
        return jsonify({"error": "user not found"}), 404
    if not character:
        return jsonify({"error": "Character not found"}), 404
    exists = Favorite.query.filter_by(user_id=user_id, character_id=people_id).first()
    if exists:
        return jsonify({"error": "Character already in favorites"}), 409

    new_fav = Favorite(user_id=user_id, character_id=people_id)
    db.session.add(new_fav)
    db.session.commit()
    return jsonify({"message": f"Character {people_id} added to favorites for user {user_id}"}), 201

# DELETE /favorite/planet/<int:user_id>/<int:planet_id>
@app.route('/favorite/planet/<int:user_id>/<int:planet_id>', methods=['DELETE'])
def delete_favorite_planet(user_id, planet_id):
    favorite = Favorite.query.filter_by(user_id=user_id, planet_id=planet_id).first()
    if not favorite:
        return jsonify({"error": "Favorite planet not found"}), 404

    db.session.delete(favorite)
    db.session.commit()
    return jsonify({"message": f"Favorite planet {planet_id} removed for user {user_id}"}), 200

# DELETE /favorite/people/<int:user_id>/<int:people_id>
@app.route('/favorite/people/<int:user_id>/<int:people_id>', methods=['DELETE'])
def delete_favorite_people(user_id, people_id):
    favorite = Favorite.query.filter_by(user_id=user_id, character_id=people_id).first()
    if not favorite:
        return jsonify({"error": "Favorite character not found"}), 404

    db.session.delete(favorite)
    db.session.commit()
    return jsonify({"message": f"Favorite character {people_id} removed for user {user_id}"}), 200

if __name__ == '__main__':
    PORT = int(os.environ.get('PORT', 3000))
    app.run(host='0.0.0.0', port=PORT, debug=False)

    


