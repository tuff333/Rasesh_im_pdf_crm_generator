# EMPTY FOR NOW - will add Contact CRM logic here
from flask import render_template
from blueprints.contacts import contacts_bp

@contacts_bp.route('/')
def dashboard():
    return render_template('contacts/dashboard.html')