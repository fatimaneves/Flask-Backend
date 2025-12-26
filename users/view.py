from pprint import pprint
from flask import Blueprint, jsonify, request, send_file
from flask_cors import cross_origin
from flask_jwt_extended import get_jwt_identity
from flask_jwt_extended import jwt_required
from extensions import user
import json
from bson import ObjectId, json_util

users_bp = Blueprint('users', __name__, url_prefix='/users')


@users_bp.route('/', methods=['GET'])
@jwt_required()
def get_all_users():
    current_user = get_jwt_identity()
    admin_filter = {"email":  current_user}
    admin = user.find_one(admin_filter)

    if admin['is_admin'] != True:
        return jsonify({"error": "Não tem acesso para registar um utilizador"}), 401

    get_list_of_users = user.find({})

    list_of_users = []
    for user_for in get_list_of_users:
        list_of_users.append({
            "_id": ObjectId(user_for['_id']),
            "name":  user_for['name'],
            "email":  user_for['email'],
            "is_admin": user_for['is_admin']
        })

    list_users_data = {
        "users": list_of_users
    }

    return json.loads(json_util.dumps(list_users_data))


@users_bp.route('/<string:user_id>/', methods=['DELETE'])
@jwt_required()
def delete_user(user_id):
    current_user = get_jwt_identity()
    admin_filter = {"email":  current_user}
    admin = user.find_one(admin_filter)

    if admin['is_admin'] != True:
        return jsonify({"error": "Não tem acesso para registar um utilizador"}), 401

    filter = {"_id":  ObjectId(user_id)}
    if user.find_one(filter) == None:
        return jsonify({"error": "Não existe utilizador com o id"+user_id}), 400

    deleted_user = user.find_one_and_delete(filter)

    return jsonify({"msg": "Utilizador apagado com sucesso"})


@users_bp.route('/<string:user_id>/', methods=['GET'])
@cross_origin()
@jwt_required()
def user_information(user_id):
    current_user = get_jwt_identity()
    admin_filter = {"email":  current_user}
    admin = user.find_one(admin_filter)

    if admin['is_admin'] != True:
        return jsonify({"error": "Não tem acesso para registar um utilizador"}), 401

    filter = {"_id":  ObjectId(user_id)}
    if user.find_one(filter) == None:
        return jsonify({"error": "Não existe utilizador com o id"+user_id}), 400

    finded_user = user.find_one(filter)
    finded_user.pop("password")
    return json.loads(json_util.dumps(finded_user))
