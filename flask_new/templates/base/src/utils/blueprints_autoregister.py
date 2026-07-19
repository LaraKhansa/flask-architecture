import os
from pathlib import Path
from importlib import import_module
from flask import Blueprint


def get_caller_info(app: Blueprint) -> tuple:
    module_name = app.import_name
    directory = Path(app.root_path)
    return module_name, directory


def register_blueprints(app: Blueprint, caller_dir: str = None, caller_name: str = None) -> None:
    if caller_dir is None or caller_name is None:
        caller_name, caller_dir = get_caller_info(app)

    for file in os.listdir(caller_dir):
        if file.endswith('.py') and file != '__init__.py':
            module_name = caller_name + '.' + file[:-3]
            module = import_module(module_name, package=caller_name)
            try:
                blueprint = module.app
                if not isinstance(blueprint, Blueprint):
                    raise ImportError('app object is not a Blueprint')
            except (ImportError, AttributeError):
                continue
            app.register_blueprint(blueprint)

        elif os.path.isdir(os.path.join(caller_dir, file)) and not file.startswith('_'):
            folder = caller_name + '.' + file
            try:
                module = import_module(folder + '.app', package=caller_name)
                blueprint = module.create_app()
                if not isinstance(blueprint, Blueprint):
                    raise AttributeError('create_app did not return a Blueprint')
                register_blueprints(blueprint, Path(module.__file__).parent, module.__name__)
                app.register_blueprint(blueprint)
            except (ImportError, AttributeError):
                continue
