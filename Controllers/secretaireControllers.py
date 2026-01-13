from flask import Blueprint, render_template, request, redirect, url_for, session, flash, current_app, jsonify
from Modeles.secretaireModele import Secretaire
from Modeles.patients import Patient
from Modeles.rendezvous import RendezVous
from Modeles.medecinModele import Medecin
from DAO.secretaireDAO import SecretaireDAO
from DAO.patientDAO import PatientDAO
from DAO.rendezvousDAO import RendezVousDAO
from DAO.medecinDAO import MedecinDAO
from Services.auth_service import secretaire_required
from datetime import datetime

secretaire_bp = Blueprint('secretaire', __name__, url_prefix='/secretaire')


# ---------------- Connexion ----------------
@secretaire_bp.route("/connexionSecretaire", methods=["GET", "POST"])
def connexionSecretaire():
    error = None
    
    if request.method == "POST":
        email = request.form.get("emailConnexion")
        mdp = request.form.get("mdpConnexion")
        
        try:
            # Validation Email Format
            from Services.auth_service import validate_email_format
            is_valid, msg = validate_email_format(email)
            if not is_valid:
                flash(msg, 'error')
                return render_template("secretaire/connexionSecretaire.html", error=msg)

            secretaire_dao = SecretaireDAO()
            secretaire = secretaire_dao.authenticate(email, mdp)
            print(secretaire)
            if secretaire:
                session['role'] = 'secretaire'
                session['secretaire_connecte'] = secretaire.email
                session['nom_secretaire'] = f"{secretaire.prenom} {secretaire.nom}"
                session['id_secretaire'] = secretaire.id
                flash('Connexion réussie!', 'success')
                return redirect(url_for('secretaire.accueilSecretaire'))
            else:
                error = "Email ou mot de passe incorrect"
                flash(error, 'error')
        except Exception as e:
            error = f"Erreur de connexion: {str(e)}"
            flash(error, 'error')
    
    return render_template("secretaire/connexionSecretaire.html", error=error)


# ---------------- Accueil ----------------
@secretaire_bp.route("/accueilSecretaire")
@secretaire_required
def accueilSecretaire():
    try:
        patient_dao = PatientDAO()
        patients = patient_dao.get_all()
        # Simple stats for demo/ready-to-use
        patients_count = len(patients)
        admissions_today = len([p for p in patients if p.date_creation and p.date_creation.date() == datetime.now().date()])
        
        return render_template(
            "secretaire/accueilSecretaire.html",
            nom_secretaire=session.get('nom_secretaire'),
            email=session.get('secretaire_connecte'),
            patients_count=patients_count,
            admissions_today=admissions_today
        )
    except Exception as e:
        flash(f'Erreur chargement stats: {str(e)}', 'error')
        return render_template(
            "secretaire/accueilSecretaire.html",
            nom_secretaire=session.get('nom_secretaire'),
            email=session.get('secretaire_connecte'),
            patients_count=0,
            admissions_today=0
        )

# ---------------- Déconnexion ----------------
@secretaire_bp.route("/deconnexionSecretaire")
def deconnexionSecretaire():
    session.clear()
    flash('Déconnexion réussie', 'success')
    return redirect(url_for('secretaire.connexionSecretaire'))


# ---------------- Ajout Patient ----------------
@secretaire_bp.route("/ajoutPatient", methods=["GET", "POST"])
@secretaire_required
def ajoutPatient():
    if request.method == "POST":
        try:
            # Validation Telephone
            telephone = request.form.get("telPatient")
            from Services.auth_service import validate_phone_format
            is_valid_phone, msg_phone = validate_phone_format(telephone)
            if not is_valid_phone:
                flash(msg_phone, 'error')
                return render_template("secretaire/ajoutPatient.html")

            date_str = request.form.get("date_naissancePatient")
            date_obj = datetime.strptime(date_str, "%Y-%m-%d").date() if date_str else None

            patient = Patient(
                prenom=request.form.get("prenomPatient"),
                nom=request.form.get("nomPatient"),
                adresse=request.form.get("adressePatient"),
                date_naissance=date_obj,
                lieu_naissance=request.form.get("lieu_naissancePatient"),
                telephone=request.form.get("telPatient"),
                sexe=request.form.get("sexePatient")
            )

            patient_dao = PatientDAO()
            patient_dao.create(patient)

            flash('Patient ajouté avec succès!', 'success')
            return redirect(url_for("secretaire.liste_patients"))

        except Exception as e:
            flash(f'Erreur: {str(e)}', 'error')

    return render_template("secretaire/ajoutPatient.html")


# ---------------- Liste Patients ----------------
@secretaire_bp.route('/api/search_patients')
@secretaire_required
def api_search_patients():
    query = request.args.get('q', '')
    patient_dao = PatientDAO()
    patients = patient_dao.search(query)
    return jsonify([p.to_dict() for p in patients])

@secretaire_bp.route("/listePatients")
@secretaire_required
def liste_patients():
    try:
        page = request.args.get('page', 1, type=int)
        search_query = request.args.get('q', '')
        patient_dao = PatientDAO()
        pagination = None

        if search_query:
            patients = patient_dao.search(search_query)
        else:
            pagination = patient_dao.get_all_paginated(page=page, per_page=10)
            patients = pagination.items
            
        return render_template("listePatient.html", patients=patients, role="secretaire", query=search_query, pagination=pagination)
    except Exception as e:
        flash(f'Erreur: {str(e)}', 'error')
        return render_template("listePatient.html", patients=[], role="secretaire", query='')
# ---------------- Planning Rendez-vous ----------------
@secretaire_bp.route("/planning")
@secretaire_required
def planning():
    try:
        rv_dao = RendezVousDAO()
        rendezvous = rv_dao.get_all()
        
        # Get doctors and patients for the add form
        med_dao = MedecinDAO()
        pat_dao = PatientDAO()
        medecins = med_dao.get_all()
        patients = pat_dao.get_all()
        
        return render_template("rendezvous/planning.html", 
                             rendezvous=rendezvous,
                             medecins=medecins,
                             patients=patients)
    except Exception as e:
        flash(f'Erreur: {str(e)}', 'error')
        return redirect(url_for("secretaire.accueilSecretaire"))

@secretaire_bp.route("/ajouterRendezVous", methods=["POST"])
@secretaire_required
def ajouter_rendezvous():
    try:
        patient_id = request.form.get("patient_id")
        medecin_id = request.form.get("medecin_id")
        date_heure_str = request.form.get("date_heure")
        motif = request.form.get("motif")
        
        date_heure = datetime.strptime(date_heure_str, "%Y-%m-%dT%H:%M")
        
        rv = RendezVous(
            patient_id=patient_id,
            medecin_id=medecin_id,
            date_heure=date_heure,
            motif=motif
        )
        
        rv_dao = RendezVousDAO()
        rv_dao.create(rv)
        
        flash('Rendez-vous programmé avec succès!', 'success')
    except Exception as e:
        flash(f'Erreur lors de la programmation: {str(e)}', 'error')
        
    return redirect(url_for("secretaire.planning"))

@secretaire_bp.route("/confirmerRendezVous/<int:id>", methods=["POST"])
@secretaire_required
def confirmer_rendezvous(id):
    try:
        rv_dao = RendezVousDAO()
        rv_dao.update_status(id, "Confirmé")
        flash('Rendez-vous confirmé.', 'success')
    except Exception as e:
        flash(f'Erreur: {str(e)}', 'error')
    return redirect(url_for("secretaire.planning"))

@secretaire_bp.route("/annulerRendezVous/<int:id>", methods=["POST"])
@secretaire_required
def annuler_rendezvous(id):
    try:
        rv_dao = RendezVousDAO()
        rv_dao.update_status(id, "Annulé")
        flash('Rendez-vous annulé.', 'info')
    except Exception as e:
        flash(f'Erreur: {str(e)}', 'error')
    return redirect(url_for("secretaire.planning"))