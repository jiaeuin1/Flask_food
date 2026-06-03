from application import db
from datetime import datetime


class BaseModel(db.Model):
    __abstract__ = True

    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment='表di')
    created_at = db.Column(db.DateTime, default=datetime.now, comment='创建时间')
