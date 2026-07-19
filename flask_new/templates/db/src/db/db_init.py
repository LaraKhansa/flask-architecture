from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

db = SQLAlchemy(engine_options={'pool_pre_ping': True})


def connect_app_db(app):
    db.init_app(app)
    with app.app_context():
        db.create_all()
        Migrate(app, db)
