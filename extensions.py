from flask_bcrypt import Bcrypt
from pymongo import MongoClient

client = MongoClient('localhost', 27017)

db = client.tp_cd
simulations = db.simulations
user = db.user

bcrypt = Bcrypt()

