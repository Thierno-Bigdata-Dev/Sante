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

def validate_password_strength(password):
    """
    Valide la complexité du mot de passe.
    Retourne (bool, message).
    Critères:
    - Min 8 caractères
    - Au moins une majuscule
    - Au moins une minuscule
    - Au moins un chiffre
    """
    import re
    if len(password) < 8:
        return False, "Le mot de passe doit contenir au moins 8 caractères."
    if not re.search(r"[a-z]", password):
        return False, "Le mot de passe doit contenir au moins une lettre minuscule."
    if not re.search(r"[A-Z]", password):
        return False, "Le mot de passe doit contenir au moins une lettre majuscule."
    if not re.search(r"\d", password):
        return False, "Le mot de passe doit contenir au moins un chiffre."
    return True, "Mot de passe valide."

def validate_email_format(email):
    """
    Valide le format de l'adresse email.
    Retourne (bool, message).
    """
    import re
    pattern = r'^[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}$'
    if not re.match(pattern, email, re.IGNORECASE):
        return False, "Format d'email invalide."
    return True, "Email valide."

def validate_phone_format(phone):
    """
    Valide le format du numéro de téléphone (Sénégal).
    Accepte: +221xxxxxxxxx, 00221xxxxxxxxx, 7xxxxxxxx, 3xxxxxxxx
    Ignored characters: space, dot, dash.
    Retourne (bool, message).
    """
    import re
    # Remove separators
    clean_phone = re.sub(r'[\s.-]', '', phone)
    
    # Regex loosely based on plan but flexible for backend
    # Accepts +221... or just 9 digits starting with 7 or 33
    pattern = r'^(\+221|00221)?(7[05-8]|3[03])[0-9]{7}$'
    
    if not re.match(pattern, clean_phone):
        return False, "Numéro de téléphone invalide (Format attendu: +221 77 123 45 67)."
        
    return True, "Numéro valide."