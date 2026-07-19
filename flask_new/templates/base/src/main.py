import os
from pathlib import Path
from dotenv import load_dotenv
load_dotenv()

from flask import Flask
from app import create_app
from utils.blueprints_autoregister import register_blueprints


flask_app = Flask(
    __name__,
    template_folder=os.path.join(os.path.dirname(__file__), 'templates'),
    static_folder=os.path.join(os.path.dirname(__file__), 'static')
)
flask_app.secret_key = os.getenv('FLASK_SECRET_KEY')

root_blueprint = create_app()
register_blueprints(
    root_blueprint,
    caller_dir=Path(__file__).parent / 'app',
    caller_name='app'
)
flask_app.register_blueprint(root_blueprint)


if __name__ == '__main__':
    flask_app.run(debug=True)
