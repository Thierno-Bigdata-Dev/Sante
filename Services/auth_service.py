from functools import wraps
from flask import redirect, url_for, session, flash

def secretaire_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'role' not in session or session['role'] != 'secretaire':
            flash("Accès réservé au secrétaire.", "error")
            return redirect(url_for("secretaire.connexionSecretaire"))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'role' not in session or session['role'] != 'admin':
            flash("Accès réservé à l'administrateur.", "error")
            return redirect(url_for("admin.connexionAdmin"))  
        return f(*args, **kwargs)
    return decorated_function

def medecin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'role' not in session or session['role'] != 'medecin':
            flash("Accès réservé au médecin.", "error")
            return redirect(url_for("medecin.connexionMedecin"))  
        return f(*args, **kwargs)
    return decorated_function