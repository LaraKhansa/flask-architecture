import os
from pathlib import Path
from dotenv import load_dotenv
load_dotenv()

from flask import Flask
from app import create_app
from db.db_init import connect_app_db
from utils.blueprints_autoregister import register_blueprints
from utils.paths import db_path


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

flask_app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{db_path}"
connect_app_db(flask_app)


if __name__ == '__main__':
    flask_app.run(debug=True)
