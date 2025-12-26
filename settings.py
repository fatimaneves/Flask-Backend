class Config(object):
    FLASK_DEBUG = False
    TESTING = False
    JWT_SECRET_KEY = "ASDWREQSFAEWQ" # Isto devia ser uma variavel de ambiente por razões de segurança

class DevelopmentConfig(Config):
    DEVELOPMENT = True
    FLASK_DEBUG = True