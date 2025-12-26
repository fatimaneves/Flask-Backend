from email import header
import json
from bson import ObjectId, json_util
from flask import Blueprint, jsonify, request, send_file
from flask_cors import cross_origin
from extensions import simulations, user
from flask_jwt_extended import get_jwt_identity
from flask_jwt_extended import jwt_required

simulation_bp = Blueprint('simulations', __name__, url_prefix="/simulations")

# Rota criar simulação
@simulation_bp.route('/', methods=['POST'])
def create_simulation():
    data = {
        "n_machines": request.json['n_machines'],
        "n_jobs": request.json['n_jobs'],
        "n_operations": request.json['n_operations'],
        "jobs": None
    }

    #Insere na base de dados o objecto data
    insert_result = simulations.insert_one(data)
    
    #Procurar o objeto inserido na base de dados pelo o id
    simulation = simulations.find_one(
        {"_id": ObjectId(insert_result.inserted_id)})

    #retornar o objeto em formato json
    return json.loads(json_util.dumps(simulation))


# Rota obter informação de uma simulação pelo id
@simulation_bp.route('/<string:simulation_id>/', methods=['GET'])
@jwt_required()
def get_simulation(simulation_id: str):

    #Filer é um objeto com id
    filter = {"_id":  ObjectId(simulation_id)}

    #Procurar simulação com o find_one(filter = objectId)
    simulation = simulations.find_one(filter)

    #retornar simulação encontrada
    return json.loads(json_util.dumps(simulation))



@simulation_bp.route('/', methods=['GET'])
def get_all_simulations():
    all_simulations = simulations.find({})

    list_of_simulations = []
    for simulation in all_simulations:
        list_of_simulations.append({
            "_id": ObjectId(simulation['_id']),
            "n_machines":  simulation['n_machines'],
            "n_jobs":  simulation['n_jobs'],
            "n_operations": simulation['n_operations'],
            "jobs": simulation['jobs']
        })

    list_simulations_data = {
        "simulations": list_of_simulations
    }

    return json.loads(json_util.dumps(list_simulations_data))

@simulation_bp.route('/<string:simulation_id>/', methods=['DELETE'])
@cross_origin()
def delete_simulation(simulation_id):
    
    filter = {"_id":  ObjectId(simulation_id)}

    deleted_simulation = simulations.find_one_and_delete(filter)

    if deleted_simulation == None:
        return jsonify({"error": "Não existe simulação com o id: "+simulation_id}), 400

    return jsonify({"msg": "Simulação apagada com sucesso"})


# Rota donwload da tabela
@simulation_bp.route('/<string:simulation_id>/download/')
def downloadFile(simulation_id: str):
    # For windows you need to use drive name [ex: F:/Example.pdf]
    filter = {"_id":  ObjectId(simulation_id)}
    simulation = simulations.find_one(filter)

    with open(simulation_id+'.txt', 'w') as f:
        for sim in simulation['jobs']:
            for ope in sim['operations']:
                f.write(ope + " ")
            f.write("\n")

    path = "C:/Users/Utilizador/Documents/LESI/3 ano/2 semestre/CD/cd_tp/backend/"+simulation_id+".txt"
    return send_file(path, as_attachment=True)

