from flask import Blueprint, render_template
from models import User

view_user_bp = Blueprint('view_user', __name__)

@view_user_bp.route('/admindashboard/userdetails')
def userdetails():
    
    users = User.query.all() 

    return render_template('viewusers/viewusers.html', users=users)