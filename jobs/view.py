
import json
from bson import ObjectId, json_util
from flask import Blueprint, jsonify, request
from pymongo import ReturnDocument
from extensions import simulations


jobs_bp = Blueprint(
    'jobs', __name__, url_prefix="/<string:simulation_id>/jobs/")

#Rota criar jobs e operações
@jobs_bp.route('/', methods=['PUT'])
def create_jobs(simulation_id: str):
    filter = {"_id":  ObjectId(simulation_id)}
    simulation = simulations.find_one(filter)

    data = {
        "jobs":  request.json['jobs']
    }
    
    if(len(data['jobs']) > simulation['n_jobs']):
        return jsonify({"error": "Número de trabalhos maior que os da simulação"}), 400

    for i in range(len(data['jobs'])):
        if(len(data['jobs'][i]['operations']) > simulation['n_operations']):
            return jsonify({"error": "Número de operações maior que os da simulação"}), 400
       
    jobs = {"$set": data}

    simulation_updated = simulations.find_one_and_update(filter, jobs, return_document=ReturnDocument.AFTER)
    return json.loads(json_util.dumps(simulation_updated))
