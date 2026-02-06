from flask import Flask
from .models import db
import os
import click

def create_app(test_config=None):

    app = Flask(__name__, instance_relative_config=True)

    app.config.from_mapping(
        SECRET_KEY="dev",
        SQLALCHEMY_DATABASE_URI="sqlite:///database.sqlite.db",
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        SQLALCHEMY_ECHO= True
    )

    db.init_app(app)

    if test_config is None:
        # load the instance config
        app.config.from_pyfile('config.py', silent=True)
    else:
        # test config
        app.config.from_mapping(test_config)

    # ensure the instance folder exists
    try:
        os.makedirs(app.instance_path)
    except OSError:
        pass
    
    @app.cli.command('init-db')
    @click.option('--empty', is_flag=True, help="Create schema only, no mock data")
    def init_db_command(empty):
        """Clear the existing data and create new tables."""
        with app.app_context():
            db.create_all()
            if not empty:
                from . import mockdata
                mockdata.seed_db(db)
        click.echo('Initialized the database' + ('' if empty else ' with mock data.'))

    # BLUEPRINTS
    from NES import auth
    app.register_blueprint(auth.bp)

    from . import stories
    app.register_blueprint(stories.bp)
    app.add_url_rule('/', endpoint='index')

    return app
