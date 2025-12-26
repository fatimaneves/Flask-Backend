import json
from bson import ObjectId, json_util
from flask import Blueprint, jsonify, request, send_file
from flask_jwt_extended import get_jwt_identity
from flask_jwt_extended import jwt_required
from extensions import user
from flask_jwt_extended import create_access_token
from extensions import bcrypt
from pymongo import ReturnDocument


auth_bp = Blueprint('auth', __name__, url_prefix='/auth')


@auth_bp.route('/register/', methods=['POST'])
@jwt_required()
def register():
    current_user = get_jwt_identity()
    admin_filter = {"email":  current_user}
    admin = user.find_one(admin_filter)

    if admin['is_admin'] != True:
        return jsonify({"error": "Não tem acesso para registar um utilizador"}), 401

    data = {
        "name": request.json['name'],
        "email": request.json['email'],
        "password": bcrypt.generate_password_hash(request.json['password']),
        "is_admin": False
    }

    filter = {"email":  data["email"]}
    credentialsUser = user.find_one(filter)

    if credentialsUser:
        return jsonify({"error": "O utilizador já existe"}), 400

    insert_result = user.insert_one(data)
    simulation = user.find_one(
        {"_id": ObjectId(insert_result.inserted_id)})

    simulation.pop("password")
    return json.loads(json_util.dumps(simulation))


@auth_bp.route('/login/', methods=['POST'])
def loggin():
    data = {
        "email": request.json["email"],
        "password": request.json["password"]
    }
    filter = {"email":  data["email"]}
    credentialsUser = user.find_one(filter)

    if credentialsUser == None:
        return jsonify({"error": "Email ou palavra-passe incorretos"}), 400

    if credentialsUser['email'] != data["email"]:
        return jsonify({"error": "Email ou palavra-passe incorretos"}), 400

    if not bcrypt.check_password_hash(credentialsUser['password'], data['password']):
        return jsonify({"error": "Email ou palavra-passe incorretos"}), 400

    access_token = create_access_token(credentialsUser['email'], {
                                       "is_admin": credentialsUser['is_admin']})

    return jsonify(access_token=access_token)


@auth_bp.route('/changepassword/<string:user_id>/', methods=['POST'])
@jwt_required()
def change_password(user_id):
    current_user = get_jwt_identity()
    admin_filter = {"email":  current_user}
    admin = user.find_one(admin_filter)

    if admin['is_admin'] != True:
        return jsonify({"error": "Não tem acesso para registar um utilizador"}), 401

    data = {
        "new_password": request.json["new_password"]
    }
    filter = {"_id":  ObjectId(user_id)}

    objPassword = {
        "password": bcrypt.generate_password_hash(data['new_password'])
    }

    set_data = {
        "$set": objPassword
    }

    user_updated = user.find_one_and_update(
        filter, set_data, return_document=ReturnDocument.AFTER)

    return json.loads(json_util.dumps(user_updated))
