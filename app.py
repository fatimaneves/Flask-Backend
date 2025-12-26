from flask import Flask
from simulations.view import simulation_bp
from auth.views import auth_bp
from jobs.view import jobs_bp
from google.view import google_bp
from users.view import users_bp
from production_plan.views import production_plan_bp
from flask_jwt_extended import JWTManager
from flask_cors import CORS


def create_app(config_object):
    app = Flask(__name__.split(".")[0])
    CORS(app)
    app.config.from_object(config_object)
    register_blueprints(app)

    @app.after_request
    def after_request(response):
        header = response.headers
        header['Access-Control-Allow-Origin'] = '*'
        header['Access-Control-Allow-Headers'] = 'Content-Type, Authorization'
        header['Access-Control-Allow-Methods'] = 'OPTIONS, HEAD, GET, POST, DELETE, PUT'
        print(header)
        return response
    after_request
    return app


# Registar Rota
def register_blueprints(app):
    simulation_bp.register_blueprint(google_bp)
    simulation_bp.register_blueprint(jobs_bp)
    app.register_blueprint(simulation_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(production_plan_bp)


app_settings = "settings.DevelopmentConfig"
app = create_app(app_settings)
jwt = JWTManager(app)

if __name__ == "_main_":
    app.run()
