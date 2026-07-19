from pathlib import Path
from flask import Blueprint, render_template


def create_app() -> Blueprint:
    app = Blueprint(
        'index',
        __name__,
        template_folder=str(Path(__file__).parent.parent / 'templates'),
        static_folder=str(Path(__file__).parent.parent / 'static')
    )

    @app.route('/')
    def index():
        return render_template('index.html')

    return app
