from ast import literal_eval
from bson import ObjectId, json_util
from flask import Blueprint, jsonify, request, send_file
from flask_cors import cross_origin
from extensions import simulations, user
from flask_jwt_extended import get_jwt_identity
from flask_jwt_extended import jwt_required
from ortools.sat.python import cp_model

production_plan_bp = Blueprint(
    'production_plan', __name__, url_prefix="/production_plan")


@production_plan_bp.route('/', methods=['POST'])
def create_production_plan():

    # Pedir ao utilizador o plano de produção
    data = {
        "production_plan":  request.json['production_plan']
    }

    operations = []
    operations_inside = []

    # Retirar M de machine dentro das operações
    for sim in data['production_plan']:
        for op in sim['operations']:
            opes = op.replace('M', '')
            operations_inside.append(opes)
        operations.append(operations_inside)
        operations_inside = []

    # Converter em inteiros retirar strings
    out = [list(map(literal_eval, sub_list)) for sub_list in operations]

    jobs_data = out

    machines_count = 1 + max(task[0] for job in jobs_data for task in job)

    all_machines = range(machines_count)
    # Computes horizon dynamically as the sum of all durations.
    start_time = sum(task[1] for job in jobs_data for task in job)
    end_time = sum(task[2] for job in jobs_data for task in job)

    

    print(out)
