from flask import Blueprint, render_template, request, redirect, url_for, flash, session, current_app
from Modeles.medecinModele import Medecin
from Modeles.secretaireModele import Secretaire
from DAO.medecinDAO import MedecinDAO
from DAO.secretaireDAO import SecretaireDAO
from Services.auth_service import admin_required

# Blueprint avec prefix
admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

# ---------------- Authentification ----------------
@admin_bp.route("/connexionAdmin", methods=["GET", "POST"])
def connexionAdmin():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        
        if username == current_app.config['ADMIN_USER'] and \
           password == current_app.config['ADMIN_PASSWORD']:
            session['role'] = 'admin'
            session['admin_nom'] = 'Administrateur'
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
            medecin = Medecin(
                prenom=request.form.get("prenomMedecin"),
                nom=request.form.get("nomMedecin"),
                email=request.form.get("emailMedecin"),
                mdp=request.form.get("mdpMedecin"),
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

@admin_bp.route("/supprimerMedecin/<int:medecin_id>", methods=["POST"])
def supprimer_medecin(medecin_id):
    try:
        medecin_dao = MedecinDAO()
        if medecin_dao.delete(medecin_id):
            flash('Médecin supprimé avec succès!', 'success')
        else:
            flash('Médecin introuvable.', 'error')
    except Exception as e:
        flash(f'Erreur: {str(e)}', 'error')
    return redirect(url_for('admin.liste_medecins'))

# ---------------- Secrétaires ----------------
@admin_bp.route("/ajoutSecretaire", methods=["GET", "POST"])
def ajoutSecretaire():
    if request.method == "POST":
        try:
            secretaire_dao = SecretaireDAO()
            secretaire = Secretaire(
                prenom=request.form.get("prenomSecretaire"),
                nom=request.form.get("nomSecretaire"),
                email=request.form.get("emailSecretaire"),
                mdp=request.form.get("mdpSecretaire"),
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

@admin_bp.route("/supprimerSecretaire/<int:secretaire_id>", methods=["POST"])
def supprimer_secretaire(secretaire_id):
    try:
        secretaire_dao = SecretaireDAO()
        if secretaire_dao.delete(secretaire_id):
            flash('Secrétaire supprimé(e) avec succès!', 'success')
        else:
            flash('Secrétaire introuvable.', 'error')
    except Exception as e:
        flash(f'Erreur: {str(e)}', 'error')
    return redirect(url_for('admin.liste_secretaires'))