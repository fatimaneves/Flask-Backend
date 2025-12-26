
from ast import literal_eval
from asyncio.windows_events import NULL
import json
import collections
from unittest import result
from ortools.sat.python import cp_model
from bson import ObjectId, json_util
from flask import Blueprint, jsonify, request, send_file
from flask_jwt_extended import jwt_required
from pymongo import ReturnDocument
from extensions import simulations


google_bp = Blueprint(
    'google', __name__, url_prefix="/<string:simulation_id>/google/")


@google_bp.route('/', methods=['GET'])
@jwt_required()
def google_automation(simulation_id: str):
    operations_inside = []
    operations = []

    aff = []
    filter = {"_id":  ObjectId(simulation_id)}
    simulation = simulations.find_one(filter)

    if(simulation == None):
        return jsonify({"error": "Simulação não encontrada"}), 400

    for sim in simulation['jobs']:
        for op in sim['operations']:
            opes = op.replace('M', '')
            operations_inside.append(opes)
        operations.append(operations_inside)
        operations_inside = []

    print("######## \n")
    print(operations)
    print("######## \n")
    out = [list(map(literal_eval, sub_list)) for sub_list in operations]
    print(out)
    print("######## \n")
    jobs_data = out

    print(jobs_data)
    machines_count = 1 + max(task[0] for job in jobs_data for task in job)
    all_machines = range(machines_count)
    # Computes horizon dynamically as the sum of all durations.
    horizon = sum(task[1] for job in jobs_data for task in job)

    # Create the model.
    model = cp_model.CpModel()

    # Named tuple to store information about created variables.
    task_type = collections.namedtuple('task_type', 'start end interval')
    # Named tuple to manipulate solution information.
    assigned_task_type = collections.namedtuple('assigned_task_type',
                                                'start job index duration')

    # Creates job intervals and add to the corresponding machine lists.
    all_tasks = {}
    machine_to_intervals = collections.defaultdict(list)

    for job_id, job in enumerate(jobs_data):
        for task_id, task in enumerate(job):
            machine = task[0]
            duration = task[1]
            suffix = '_%i_%i' % (job_id, task_id)
            start_var = model.NewIntVar(0, horizon, 'start' + suffix)
            end_var = model.NewIntVar(0, horizon, 'end' + suffix)
            interval_var = model.NewIntervalVar(start_var, duration, end_var,
                                                'interval' + suffix)
            all_tasks[job_id, task_id] = task_type(start=start_var,
                                                   end=end_var,
                                                   interval=interval_var)
            machine_to_intervals[machine].append(interval_var)

    # Create and add disjunctive constraints.
    for machine in all_machines:
        model.AddNoOverlap(machine_to_intervals[machine])

    # Precedences inside a job.
    for job_id, job in enumerate(jobs_data):
        for task_id in range(len(job) - 1):
            model.Add(all_tasks[job_id, task_id +
                                1].start >= all_tasks[job_id, task_id].end)

    # Makespan objective.
    obj_var = model.NewIntVar(0, horizon, 'makespan')
    model.AddMaxEquality(obj_var, [
        all_tasks[job_id, len(job) - 1].end
        for job_id, job in enumerate(jobs_data)
    ])
    model.Minimize(obj_var)

    # Creates the solver and solve.
    solver = cp_model.CpSolver()
    status = solver.Solve(model)

    if status == cp_model.OPTIMAL or status == cp_model.FEASIBLE:
        print('Solution:')
        # Create one list of assigned tasks per machine.
        assigned_jobs = collections.defaultdict(list)
        for job_id, job in enumerate(jobs_data):
            for task_id, task in enumerate(job):
                machine = task[0]
                assigned_jobs[machine].append(
                    assigned_task_type(start=solver.Value(
                        all_tasks[job_id, task_id].start),
                        job=job_id,
                        index=task_id,
                        duration=task[1]))

        # Create per machine output lines.
        time = []
        taskMachine = []
        out = []
        output = ''
        for machine in all_machines:
            # Sort by starting time.
            assigned_jobs[machine].sort()
            sol_line_tasks = 'Machine ' + str(machine) + ': '
            sol_line = '           '

            for assigned_task in assigned_jobs[machine]:
                name = 'job_%i_task_%i' % (assigned_task.job,
                                           assigned_task.index)
                # Add spaces to output to align columns.
                sol_line_tasks += '%-15s' % name
                taskMachine.append(name)
                start = assigned_task.start
                duration = assigned_task.duration
                sol_tmp = '[%i,%i]' % (start, start + duration)
                time.append([start, start + duration])
                # Add spaces to output to align columns.
                sol_line += '%-15s' % sol_tmp

            out.append({
                "machine": machine,
                "operation": taskMachine,
                "job": time
            })
            taskMachine = []
            time = []
            sol_line += '\n'
            sol_line_tasks += '\n'
            output += sol_line_tasks
            output += sol_line

        # Finally print the solution found.
        data = {
            "Optimal": solver.ObjectiveValue(),
            "jobs": out
        }
        print(output)
        print('  - conflicts: %i' % solver.NumConflicts())
        print('  - branches : %i' % solver.NumBranches())
        print('  - wall time: %f s' % solver.WallTime())
        return jsonify(data)
    else:
        return('Solução não encontrada.')


@google_bp.route('/download', methods=['GET'])
def google_download(simulation_id: str):
    operations_inside = []
    operations = []

    aff = []
    filter = {"_id":  ObjectId(simulation_id)}
    simulation = simulations.find_one(filter)

    if(simulation == None):
        return jsonify({"error": "Simulação não encontrada"}), 400

    for sim in simulation['jobs']:
        for op in sim['operations']:
            opes = op.replace('M', '')
            operations_inside.append(opes)
        operations.append(operations_inside)
        operations_inside = []

    new_lst = []
    for a in operations:
        l = []
        for i in a:
            i = i[1:-1].split(',')
            t = []
            for num in i:
                t.append(int(num))
            l.append(tuple(t))
        new_lst.append(l)

    jobs_data = new_lst

    print(jobs_data)
    machines_count = 1 + max(task[0] for job in jobs_data for task in job)
    all_machines = range(machines_count)
    # Computes horizon dynamically as the sum of all durations.
    horizon = sum(task[1] for job in jobs_data for task in job)

    # Create the model.
    model = cp_model.CpModel()

    # Named tuple to store information about created variables.
    task_type = collections.namedtuple('task_type', 'start end interval')
    # Named tuple to manipulate solution information.
    assigned_task_type = collections.namedtuple('assigned_task_type',
                                                'start job index duration')

    # Creates job intervals and add to the corresponding machine lists.
    all_tasks = {}
    machine_to_intervals = collections.defaultdict(list)

    for job_id, job in enumerate(jobs_data):
        for task_id, task in enumerate(job):
            machine = task[0]
            duration = task[1]
            suffix = '_%i_%i' % (job_id, task_id)
            start_var = model.NewIntVar(0, horizon, 'start' + suffix)
            end_var = model.NewIntVar(0, horizon, 'end' + suffix)
            interval_var = model.NewIntervalVar(start_var, duration, end_var,
                                                'interval' + suffix)
            all_tasks[job_id, task_id] = task_type(start=start_var,
                                                   end=end_var,
                                                   interval=interval_var)
            machine_to_intervals[machine].append(interval_var)

    # Create and add disjunctive constraints.
    for machine in all_machines:
        model.AddNoOverlap(machine_to_intervals[machine])

    # Precedences inside a job.
    for job_id, job in enumerate(jobs_data):
        for task_id in range(len(job) - 1):
            model.Add(all_tasks[job_id, task_id +
                                1].start >= all_tasks[job_id, task_id].end)

    # Makespan objective.
    obj_var = model.NewIntVar(0, horizon, 'makespan')
    model.AddMaxEquality(obj_var, [
        all_tasks[job_id, len(job) - 1].end
        for job_id, job in enumerate(jobs_data)
    ])
    model.Minimize(obj_var)

    # Creates the solver and solve.
    solver = cp_model.CpSolver()
    status = solver.Solve(model)

    if status == cp_model.OPTIMAL or status == cp_model.FEASIBLE:
        print('Solution:')
        # Create one list of assigned tasks per machine.
        assigned_jobs = collections.defaultdict(list)
        for job_id, job in enumerate(jobs_data):
            for task_id, task in enumerate(job):
                machine = task[0]
                assigned_jobs[machine].append(
                    assigned_task_type(start=solver.Value(
                        all_tasks[job_id, task_id].start),
                        job=job_id,
                        index=task_id,
                        duration=task[1]))

        # Create per machine output lines.
        time = []
        taskMachine = []
        out = []
        output = ''
        for machine in all_machines:
            # Sort by starting time.
            assigned_jobs[machine].sort()
            sol_line_tasks = 'Machine ' + str(machine) + ': '
            sol_line = '           '

            for assigned_task in assigned_jobs[machine]:
                name = 'job_%i_task_%i' % (assigned_task.job,
                                           assigned_task.index)
                # Add spaces to output to align columns.
                sol_line_tasks += '%-15s' % name
                taskMachine.append(name)
                start = assigned_task.start
                duration = assigned_task.duration
                sol_tmp = '[%i,%i]' % (start, start + duration)
                time.append([start, start + duration])
                # Add spaces to output to align columns.
                sol_line += '%-15s' % sol_tmp

            out.append({
                "machine": machine,
                "operation": taskMachine,
                "job": time
            })
            taskMachine = []
            time = []
            sol_line += '\n'
            sol_line_tasks += '\n'
            output += sol_line_tasks
            output += sol_line

        # Finally print the solution found.
        data = {
            "Optimal": solver.ObjectiveValue(),
            "jobs": out
        }

        print(output)
        with open(simulation_id+'_Google.txt', 'w') as f:
            f.write(output + " ")

        path = "C:/Users/Utilizador/Documents/LESI/3 ano/2 semestre/CD/cd_tp/backend/" + simulation_id+"_Google.txt"
        return send_file(path, as_attachment=True)
    else:
        return('Solução não encontrada.')
