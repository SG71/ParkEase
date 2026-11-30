from extensions import db

class Admin(db.Model):
    __tablename__ = "admin"
    id = db.Column(db.Integer)
    username = db.Column(db.String(100), primary_key=True)
    password = db.Column(db.String(128), nullable=True)

