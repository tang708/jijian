from flask import Flask

app = Flask(__name__)

from app import routes
from app.ai_routes import ai_bp

app.register_blueprint(ai_bp)
