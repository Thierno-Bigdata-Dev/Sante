from flask import Blueprint, render_template, request, redirect, url_for, session, flash, current_app, session, current_app
from Modeles.medecinModele import Medecin
from Modeles.secretaireModele import Secretaire
from Modeles.adminModele import Admin
from DAO.medecinDAO import MedecinDAO
from DAO.secretaireDAO import SecretaireDAO
from DAO.adminDAO import AdminDAO
from Services.auth_service import admin_required, validate_password_strength, validate_email_format, validate_phone_format
from sqlalchemy.exc import IntegrityError

# Blueprint avec prefix
admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

# ---------------- Authentification ----------------
@admin_bp.route("/connexionAdmin", methods=["GET", "POST"])
def connexionAdmin():
    # Bootstrap: Create initial admin if table is empty
    admin_dao = AdminDAO()
    if not admin_dao.get_all():
        initial_user = current_app.config['ADMIN_USER']
        initial_pass = current_app.config['ADMIN_PASSWORD']
        initial_email = current_app.config['ADMIN_EMAIL']
        
        # Check if email is already taken by a doctor/secretary (Edge case but safe)
        if not MedecinDAO().get_by_email(initial_email) and not SecretaireDAO().get_by_email(initial_email):
            new_admin = Admin(username=initial_user, email=initial_email, mdp=initial_pass)
            admin_dao.create(new_admin)
            print(f"BOOTSTRAP: Admin '{initial_user}' created from config.")

    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        
        admin = admin_dao.authenticate(username, password)
        
        if admin:
            session['role'] = 'admin'
            session['admin_id'] = admin.id
            session['admin_nom'] = admin.username
            flash('Connexion admin réussie!', 'success')
            return redirect(url_for('admin.dashboard_admin'))
        else:
            flash('Identifiants invalides.', 'error')
            
    return render_template("admin/connexionAdmin.html")

@admin_bp.route("/deconnexionAdmin")
def deconnexionAdmin():
    session.clear()
    flash('Déconnexion réussie.', 'info')
    return redirect(url_for('admin.connexionAdmin'))

# ---------------- Dashboard ----------------
@admin_bp.route("/dashboard")
def dashboard_admin():
    try:
        medecin_dao = MedecinDAO()
        secretaire_dao = SecretaireDAO()
        medecins = [m.to_dict() for m in medecin_dao.get_all()]
        secretaires = [s.to_dict() for s in secretaire_dao.get_all()]
        return render_template("admin/dashboardAdmin.html",
                               medecins=medecins,
                               secretaires=secretaires)
    except Exception as e:
        flash(f'Erreur: {str(e)}', 'error')
        return render_template("admin/dashboardAdmin.html",
                               medecins=[],
                               secretaires=[])

# ---------------- Médecins ----------------
@admin_bp.route("/ajoutMedecin", methods=["GET", "POST"])
def ajoutMedecin():
    if request.method == "POST":
        try:
            medecin_dao = MedecinDAO()
            
            # Validation Email
            email = request.form.get("emailMedecin")
            from Services.auth_service import validate_email_format, validate_phone_format
            is_valid_email, msg_email = validate_email_format(email)
            if not is_valid_email:
                flash(msg_email, 'error')
                return render_template("admin/ajoutMedecin.html")
            
            # Unicité Email (Globale + Admin)
            secretaire_dao_check = SecretaireDAO()
            if medecin_dao.get_by_email(email) or secretaire_dao_check.get_by_email(email) or email == current_app.config['ADMIN_EMAIL']:
                flash("Cet email est déjà associé à un compte (Médecin, Secrétaire ou Admin).", 'error')
                return render_template("admin/ajoutMedecin.html")

            # Validation Telephone
            telephone = request.form.get("telMedecin")
            is_valid_phone, msg_phone = validate_phone_format(telephone)
            if not is_valid_phone:
                flash(msg_phone, 'error')
                return render_template("admin/ajoutMedecin.html")

            # Validation Password
            password = request.form.get("mdpMedecin")
            is_valid, msg = validate_password_strength(password)
            if not is_valid:
                flash(msg, 'error')
                return render_template("admin/ajoutMedecin.html")
                
            medecin = Medecin(
                prenom=request.form.get("prenomMedecin"),
                nom=request.form.get("nomMedecin"),
                email=request.form.get("emailMedecin"),
                mdp=password,
                adresse=request.form.get("adresseMedecin"),
                telephone=request.form.get("telMedecin"),
                specialite=request.form.get("specialiteMedecin", "Généraliste")
            )
            medecin_dao.create(medecin)
            flash('Médecin ajouté avec succès!', 'success')
            return redirect(url_for('admin.liste_medecins'))
        except Exception as e:
            flash(f'Erreur: {str(e)}', 'error')
    return render_template("admin/ajoutMedecin.html")

@admin_bp.route("/listeMedecins")
def liste_medecins():
    try:
        medecin_dao = MedecinDAO()
        medecins = medecin_dao.get_all()
        return render_template("admin/listeMedecins.html", medecins=[m.to_dict() for m in medecins])
    except Exception as e:
        flash(f'Erreur: {str(e)}', 'error')
        return render_template("admin/listeMedecins.html", medecins=[])

@admin_bp.route("/modifierMedecin/<int:medecin_id>", methods=["GET", "POST"])
def modifier_medecin(medecin_id):
    medecin_dao = MedecinDAO()
    medecin = medecin_dao.get_by_id(medecin_id)
    
    if not medecin:
        flash("Médecin introuvable.", 'error')
        return redirect(url_for('admin.liste_medecins'))

    if request.method == "POST":
        try:
            # Récupération données et validation
            email = request.form.get("emailMedecin")
            
            # Validation Email Format
            from Services.auth_service import validate_email_format, validate_phone_format, validate_password_strength
            is_valid_email, msg_email = validate_email_format(email)
            if not is_valid_email:
                flash(msg_email, 'error')
                return render_template("admin/modifierMedecin.html", medecin=medecin)

            # Verification Unicité (Si email a changé)
            if email != medecin.email:
                secretaire_dao_check = SecretaireDAO()
                if medecin_dao.get_by_email(email) or secretaire_dao_check.get_by_email(email) or email == current_app.config['ADMIN_EMAIL']:
                    flash("Cet email est déjà pris.", 'error')
                    return render_template("admin/modifierMedecin.html", medecin=medecin)

            # Validation Téléphone
            telephone = request.form.get("telMedecin")
            is_valid_phone, msg_phone = validate_phone_format(telephone)
            if not is_valid_phone:
                flash(msg_phone, 'error')
                return render_template("admin/modifierMedecin.html", medecin=medecin)

            # Mise à jour champs
            medecin.prenom = request.form.get("prenomMedecin")
            medecin.nom = request.form.get("nomMedecin")
            medecin.email = email
            medecin.telephone = telephone
            medecin.adresse = request.form.get("adresseMedecin")
            medecin.specialite = request.form.get("specialiteMedecin")

            # Password Check
            pwd = request.form.get("mdpMedecin")
            if pwd:
                is_valid_pwd, msg_pwd = validate_password_strength(pwd)
                if not is_valid_pwd:
                    flash(msg_pwd, 'error')
                    return render_template("admin/modifierMedecin.html", medecin=medecin)
                from werkzeug.security import generate_password_hash
                medecin.mdp = generate_password_hash(pwd)

            medecin_dao.update(medecin)
            flash("Médecin modifié avec succès.", 'success')
            return redirect(url_for('admin.liste_medecins'))

        except Exception as e:
            flash(f"Erreur: {str(e)}", 'error')
            
    return render_template("admin/modifierMedecin.html", medecin=medecin)

# ---------------- Supprimer Medecin ----------------
@admin_bp.route("/supprimerMedecin/<int:medecin_id>", methods=["POST"])
def supprimer_medecin(medecin_id):
    try:
        medecin_dao = MedecinDAO()
        if medecin_dao.delete(medecin_id):
            flash('Médecin supprimé avec succès!', 'success')
        else:
            flash('Médecin introuvable.', 'error')
    except IntegrityError:
        flash('Impossible de supprimer ce médecin car il est lié à des dossiers médicaux (Consultations, Rendez-vous).', 'error')
    except Exception as e:
        flash(f'Erreur: {str(e)}', 'error')
    return redirect(url_for('admin.liste_medecins'))

# ---------------- Secrétaires ----------------
@admin_bp.route("/ajoutSecretaire", methods=["GET", "POST"])
def ajoutSecretaire():
    if request.method == "POST":
        try:
            secretaire_dao = SecretaireDAO()
            
            # Validation Email
            email = request.form.get("emailSecretaire")
            from Services.auth_service import validate_email_format, validate_phone_format
            is_valid_email, msg_email = validate_email_format(email)
            if not is_valid_email:
                flash(msg_email, 'error')
                return render_template("admin/ajoutSecretaire.html")

            # Unicité Email (Globale + Admin)
            medecin_dao_check = MedecinDAO()
            if secretaire_dao.get_by_email(email) or medecin_dao_check.get_by_email(email) or email == current_app.config['ADMIN_EMAIL']:
                flash("Cet email est déjà associé à un compte (Médecin, Secrétaire ou Admin).", 'error')
                return render_template("admin/ajoutSecretaire.html")

            # Validation Telephone
            telephone = request.form.get("telSecretaire")
            is_valid_phone, msg_phone = validate_phone_format(telephone)
            if not is_valid_phone:
                flash(msg_phone, 'error')
                return render_template("admin/ajoutSecretaire.html")

            password = request.form.get("mdpSecretaire")
            is_valid, msg = validate_password_strength(password)
            if not is_valid:
                flash(msg, 'error')
                return render_template("admin/ajoutSecretaire.html")

            secretaire = Secretaire(
                prenom=request.form.get("prenomSecretaire"),
                nom=request.form.get("nomSecretaire"),
                email=request.form.get("emailSecretaire"),
                mdp=password,
                adresse=request.form.get("adresseSecretaire"),
                telephone=request.form.get("telSecretaire")
            )
            secretaire_dao.create(secretaire)
            flash('Secrétaire ajouté(e) avec succès!', 'success')
            return redirect(url_for("admin.liste_secretaires"))
        except Exception as e:
            flash(f'Erreur: {str(e)}', 'error')
    return render_template("admin/ajoutSecretaire.html")

@admin_bp.route("/listeSecretaires")
def liste_secretaires():
    try:
        secretaire_dao = SecretaireDAO()
        secretaires = secretaire_dao.get_all()
        return render_template("admin/listeSecretaires.html", secretaires=[s.to_dict() for s in secretaires])
    except Exception as e:
        flash(f'Erreur: {str(e)}', 'error')
        return render_template("admin/listeSecretaires.html", secretaires=[])

@admin_bp.route("/modifierSecretaire/<int:secretaire_id>", methods=["GET", "POST"])
def modifier_secretaire(secretaire_id):
    secretaire_dao = SecretaireDAO()
    secretaire = secretaire_dao.get_by_id(secretaire_id)
    
    if not secretaire:
        flash("Secrétaire introuvable.", 'error')
        return redirect(url_for('admin.liste_secretaires'))

    if request.method == "POST":
        try:
            email = request.form.get("emailSecretaire")
            
            # Validation Email Format
            from Services.auth_service import validate_email_format, validate_phone_format, validate_password_strength
            is_valid_email, msg_email = validate_email_format(email)
            if not is_valid_email:
                flash(msg_email, 'error')
                return render_template("admin/modifierSecretaire.html", secretaire=secretaire)

            # Verification Unicité (Si email a changé)
            if email != secretaire.email:
                medecin_dao_check = MedecinDAO()
                if secretaire_dao.get_by_email(email) or medecin_dao_check.get_by_email(email) or email == current_app.config['ADMIN_EMAIL']:
                    flash("Cet email est déjà pris.", 'error')
                    return render_template("admin/modifierSecretaire.html", secretaire=secretaire)

            # Validation Téléphone
            telephone = request.form.get("telSecretaire")
            is_valid_phone, msg_phone = validate_phone_format(telephone)
            if not is_valid_phone:
                flash(msg_phone, 'error')
                return render_template("admin/modifierSecretaire.html", secretaire=secretaire)

            # Mise à jour champs
            secretaire.prenom = request.form.get("prenomSecretaire")
            secretaire.nom = request.form.get("nomSecretaire")
            secretaire.email = email
            secretaire.telephone = telephone
            secretaire.adresse = request.form.get("adresseSecretaire")

            # Password Check
            pwd = request.form.get("mdpSecretaire")
            if pwd:
                is_valid_pwd, msg_pwd = validate_password_strength(pwd)
                if not is_valid_pwd:
                    flash(msg_pwd, 'error')
                    return render_template("admin/modifierSecretaire.html", secretaire=secretaire)
                from werkzeug.security import generate_password_hash
                secretaire.mdp = generate_password_hash(pwd) # Note: Secretaire uses set_password usually? Checking model.

            secretaire_dao.update(secretaire)
            flash("Secrétaire modifié(e) avec succès.", 'success')
            return redirect(url_for('admin.liste_secretaires'))

        except Exception as e:
            flash(f"Erreur: {str(e)}", 'error')
            
    return render_template("admin/modifierSecretaire.html", secretaire=secretaire)

@admin_bp.route("/supprimerSecretaire/<int:secretaire_id>", methods=["POST"])
def supprimer_secretaire(secretaire_id):
    try:
        secretaire_dao = SecretaireDAO()
        if secretaire_dao.delete(secretaire_id):
            flash('Secrétaire supprimé(e) avec succès!', 'success')
        else:
            flash('Secrétaire introuvable.', 'error')
    except IntegrityError:
        flash('Impossible de supprimer ce secrétaire car il est lié à des enregistrements système.', 'error')
    except Exception as e:
        flash(f'Erreur: {str(e)}', 'error')
    return redirect(url_for('admin.liste_secretaires'))

# ---------------- Gestion des Administrateurs ----------------
@admin_bp.route("/ajoutAdmin", methods=["GET", "POST"])
@admin_required
def ajoutAdmin():
    if request.method == "POST":
        try:
            username = request.form.get("usernameAdmin")
            email = request.form.get("emailAdmin")
            password = request.form.get("mdpAdmin")

            # Validations
            is_valid_email, msg_email = validate_email_format(email)
            if not is_valid_email:
                flash(msg_email, 'error')
                return render_template("admin/ajoutAdmin.html")

            is_valid_pwd, msg_pwd = validate_password_strength(password)
            if not is_valid_pwd:
                flash(msg_pwd, 'error')
                return render_template("admin/ajoutAdmin.html")

            # Check Uniqueness (Global)
            admin_dao = AdminDAO()
            if admin_dao.get_by_email(email) or MedecinDAO().get_by_email(email) or SecretaireDAO().get_by_email(email):
                flash("Cet email est déjà utilisé.", 'error')
                return render_template("admin/ajoutAdmin.html")

            if admin_dao.get_by_username(username):
                flash("Ce nom d'utilisateur est déjà pris.", 'error')
                return render_template("admin/ajoutAdmin.html")

            # Creation
            new_admin = Admin(username=username, email=email, mdp=password)
            admin_dao.create(new_admin)
            flash("Nouvel administrateur créé avec succès.", 'success')
            return redirect(url_for('admin.liste_admins'))

        except Exception as e:
            flash(f"Erreur: {str(e)}", 'error')

    return render_template("admin/ajoutAdmin.html")

@admin_bp.route("/listeAdmins")
@admin_required
def liste_admins():
    admin_dao = AdminDAO()
    admins = admin_dao.get_all()
    return render_template("admin/listeAdmins.html", admins=admins)

@admin_bp.route("/supprimerAdmin/<int:admin_id>", methods=["POST"])
@admin_required
def supprimer_admin(admin_id):
    # Prevent self-deletion
    if session.get('admin_id') == admin_id:
        flash("Vous ne pouvez pas supprimer votre propre compte.", 'error')
        return redirect(url_for('admin.liste_admins'))
        
    admin_dao = AdminDAO()
    if admin_dao.delete(admin_id):
        flash("Administrateur supprimé.", 'success')
    else:
        flash("Erreur lors de la suppression.", 'error')
    return redirect(url_for('admin.liste_admins'))