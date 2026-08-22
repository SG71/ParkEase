from flask.cli import AppGroup
from extensions import db
from models import Admin
import click
#flask db-commands create-admin``
commands = AppGroup('db-commands')

@commands.command('create-admin')
def create_admin():
    with db.session.begin():
        admin = Admin(id = 1, username="Admin", password="qwert12345")
        db.session.add(admin)
        click.echo("Admin user created successfully.")