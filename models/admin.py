from models.model import db

class Admin(db.Model):
    __tablename__ = "admin"
    username = db.Column(db.String(100), primary_key=True)
    password = db.Column(db.String(128), nullable=True)

