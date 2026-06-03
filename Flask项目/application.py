from flask import Flask, render_template, redirect, url_for, jsonify, request, session, flash
from flask_sqlalchemy import SQLAlchemy
import os

class Application(Flask):
    def __init__(self, import_name, template_folder=None, static_folder=None, root_path=None):
        super(Application,self).__init__(import_name,
                         template_folder=template_folder,
                         static_folder=static_folder,
                         root_path=root_path
                         )

        self.config.from_pyfile('config/base_setting.py')

        if 'ops_config' in os.environ:
            self.config.from_pyfile('config/production.py')
        else:
            self.config.from_pyfile('config/local_setting.py')

        db.init_app(self)

db = SQLAlchemy()

app = Application(__name__, template_folder=os.getcwd()+'/web/templates', static_folder=os.getcwd()+'/web/static',
                  root_path=os.getcwd())

from web.models.food.food_models import *

with app.app_context():
    db.create_all()