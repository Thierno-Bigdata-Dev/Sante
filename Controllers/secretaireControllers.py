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
        
        # Optimized stats
        patients_count = patient_dao.count_all()
        admissions_today = patient_dao.count_created_today()
        recent_patients = patient_dao.get_recent(limit=5)
        
        # Pending appointments for reminder
        rv_dao = RendezVousDAO()
        pending_appointments = rv_dao.count_pending()
        
        # Simulated metric until "Access/Arrival Time" is implemented
        # Could be based on appointments count later
        avg_wait_time = "12 min" 
        
        return render_template(
            "secretaire/accueilSecretaire.html",
            nom_secretaire=session.get('nom_secretaire'),
            email=session.get('secretaire_connecte'),
            patients_count=patients_count,
            admissions_today=admissions_today,
            recent_patients=recent_patients,
            avg_wait_time=avg_wait_time,
            pending_appointments=pending_appointments
        )
    except Exception as e:
        flash(f'Erreur chargement stats: {str(e)}', 'error')
        return render_template(
            "secretaire/accueilSecretaire.html",
            nom_secretaire=session.get('nom_secretaire'),
            email=session.get('secretaire_connecte'),
            patients_count=0,
            admissions_today=0,
            recent_patients=[],
            avg_wait_time="--",
        )

@secretaire_bp.route('/api/dashboard_stats')
@secretaire_required
def api_dashboard_stats():
    try:
        patient_dao = PatientDAO()
        rv_dao = RendezVousDAO()
        
        stats = {
            'patients_count': patient_dao.count_all(),
            'admissions_today': patient_dao.count_created_today(),
            'pending_appointments': rv_dao.count_pending()
        }
        return jsonify(stats)
    except Exception as e:
        return jsonify({'error': str(e)}), 500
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
                return render_template("secretaire/ajoutPatient.html", current_date=datetime.now().strftime('%Y-%m-%d'))

            # Date limits calculation
            today = datetime.now().date()
            # Max date = Today (allow newborns)
            max_date_val = today
            
            # Min date = 120 years ago
            try:
                min_date_val = today.replace(year=today.year - 120)
            except ValueError:
                min_date_val = today.replace(year=today.year - 120, day=28)

            date_str = request.form.get("date_naissancePatient")
            date_obj = datetime.strptime(date_str, "%Y-%m-%d").date() if date_str else None

            if date_obj:
                # Allow today (future is still forbidden)
                if date_obj > today:
                    flash("La date de naissance ne peut pas être dans le futur.", "error")
                    return render_template("secretaire/ajoutPatient.html", current_date=max_date_val.strftime('%Y-%m-%d'), min_date=min_date_val.strftime('%Y-%m-%d'))
                
                age = today.year - date_obj.year - ((today.month, today.day) < (date_obj.month, date_obj.day))
                # Allow 0 to 120 years
                if not (0 <= age <= 120):
                    flash(f"L'âge du patient doit être compris entre 0 et 120 ans. (Âge calculé: {age} ans)", "error")
                    return render_template("secretaire/ajoutPatient.html", current_date=max_date_val.strftime('%Y-%m-%d'), min_date=min_date_val.strftime('%Y-%m-%d'))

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

    # Date limits for GET request
    today = datetime.now().date()
    max_date_val = today
    
    try:
        min_date_val = today.replace(year=today.year - 120)
    except ValueError:
        min_date_val = today.replace(year=today.year - 120, day=28)

    return render_template("secretaire/ajoutPatient.html", 
                         current_date=max_date_val.strftime('%Y-%m-%d'), 
                         min_date=min_date_val.strftime('%Y-%m-%d'))


@secretaire_bp.route("/modifier_patient/<int:id>", methods=["GET", "POST"])
@secretaire_required
def modifier_patient(id):
    patient_dao = PatientDAO()
    patient = patient_dao.get_by_id(id)

    if not patient:
        flash("Patient introuvable", "error")
        return redirect(url_for("secretaire.liste_patients"))
    
    # Date limits calculation
    today = datetime.now().date()
    max_date_val = today
    
    try:
        min_date_val = today.replace(year=today.year - 120)
    except ValueError:
        min_date_val = today.replace(year=today.year - 120, day=28)

    if request.method == "POST":
        try:
            # Validation Telephone
            telephone = request.form.get("telPatient")
            from Services.auth_service import validate_phone_format
            is_valid_phone, msg_phone = validate_phone_format(telephone)
            if not is_valid_phone:
                flash(msg_phone, 'error')
                return render_template("secretaire/modifierPatient.html", 
                                     patient=patient, 
                                     current_date=max_date_val.strftime('%Y-%m-%d'), 
                                     min_date=min_date_val.strftime('%Y-%m-%d'))
            
            date_str = request.form.get("date_naissancePatient")
            date_obj = datetime.strptime(date_str, "%Y-%m-%d").date() if date_str else None

            if date_obj:
                # Allow today (future is still forbidden)
                if date_obj > today:
                    flash("La date de naissance ne peut pas être dans le futur.", "error")
                    return render_template("secretaire/modifierPatient.html", 
                                         patient=patient, 
                                         current_date=max_date_val.strftime('%Y-%m-%d'), 
                                         min_date=min_date_val.strftime('%Y-%m-%d'))

                age = today.year - date_obj.year - ((today.month, today.day) < (date_obj.month, date_obj.day))
                # Allow 0 to 120 years
                if not (0 <= age <= 120):
                    flash(f"L'âge du patient doit être compris entre 0 et 120 ans. (Âge calculé: {age} ans)", "error")
                    return render_template("secretaire/modifierPatient.html", 
                                         patient=patient, 
                                         current_date=max_date_val.strftime('%Y-%m-%d'), 
                                         min_date=min_date_val.strftime('%Y-%m-%d'))

            # Update fields
            patient.prenom = request.form.get("prenomPatient")
            patient.nom = request.form.get("nomPatient")
            patient.adresse = request.form.get("adressePatient")
            patient.date_naissance = date_obj
            patient.lieu_naissance = request.form.get("lieu_naissancePatient")
            patient.telephone = telephone
            patient.sexe = request.form.get("sexePatient")

            patient_dao.update(patient)
            flash("Patient modifié avec succès", "success")
            return redirect(url_for("secretaire.liste_patients"))

        except Exception as e:
            flash(f"Erreur: {str(e)}", "error")
            
    return render_template("secretaire/modifierPatient.html", 
                         patient=patient, 
                         current_date=max_date_val.strftime('%Y-%m-%d'), 
                         min_date=min_date_val.strftime('%Y-%m-%d'))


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

@secretaire_bp.route("/modifier_profil", methods=["GET", "POST"])
@secretaire_required
def modifier_profil():
    secretaire_dao = SecretaireDAO()
    secretaire_id = session.get('id_secretaire')
    secretaire = secretaire_dao.get_by_id(secretaire_id)
    
    if not secretaire:
        flash("Secrétaire introuvable.", 'error')
        return redirect(url_for('secretaire.accueilSecretaire'))

    if request.method == "POST":
        try:
            from Services.auth_service import validate_email_format, validate_phone_format, validate_password_strength
            from DAO.medecinDAO import MedecinDAO
            from DAO.adminDAO import AdminDAO

            email = request.form.get("emailSecretaire")
            
            # Validation Email Format
            is_valid_email, msg_email = validate_email_format(email)
            if not is_valid_email:
                flash(msg_email, 'error')
                return render_template("secretaire/modifierProfil.html", secretaire=secretaire)

            # Verification Unicité (Si email a changé)
            if email != secretaire.email:
                medecin_dao_check = MedecinDAO()
                if secretaire_dao.get_by_email(email) or medecin_dao_check.get_by_email(email) or email == current_app.config['ADMIN_EMAIL']:
                    flash("Cet email est déjà pris par un autre compte.", 'error')
                    return render_template("secretaire/modifierProfil.html", secretaire=secretaire)

            # Validation Téléphone
            telephone = request.form.get("telSecretaire")
            is_valid_phone, msg_phone = validate_phone_format(telephone)
            if not is_valid_phone:
                flash(msg_phone, 'error')
                return render_template("secretaire/modifierProfil.html", secretaire=secretaire)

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
                    return render_template("secretaire/modifierProfil.html", secretaire=secretaire)
                from werkzeug.security import generate_password_hash
                secretaire.mdp = generate_password_hash(pwd)

            secretaire_dao.update(secretaire)
            
            # Mise à jour de la session
            session['nom_secretaire'] = f"{secretaire.prenom} {secretaire.nom}"
            session['secretaire_connecte'] = secretaire.email
            
            flash("Profil mis à jour avec succès.", 'success')
            return redirect(url_for('secretaire.accueilSecretaire'))

        except Exception as e:
            flash(f"Erreur lors de la mise à jour : {str(e)}", 'error')
            
    return render_template("secretaire/modifierProfil.html", secretaire=secretaire)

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

@secretaire_bp.route("/modifier_rendezvous/<int:id>", methods=["GET", "POST"])
@secretaire_required
def modifier_rendezvous(id):
    rv_dao = RendezVousDAO()
    rv = rv_dao.get_by_id(id)

    if not rv:
        flash("Rendez-vous introuvable", "error")
        return redirect(url_for("secretaire.planning"))

    if request.method == "POST":
        try:
            date_heure_str = request.form.get("date_heure")
            rv.date_heure = datetime.strptime(date_heure_str, "%Y-%m-%dT%H:%M")
            rv.motif = request.form.get("motif")
            
            medecin_id = request.form.get("medecin_id")
            if medecin_id:
                rv.medecin_id = medecin_id

            rv_dao.update(rv)
            flash("Rendez-vous modifié avec succès", "success")
            return redirect(url_for("secretaire.planning"))
        except Exception as e:
            flash(f"Erreur: {str(e)}", "error")
    
    from DAO.medecinDAO import MedecinDAO
    med_dao = MedecinDAO()
    medecins = med_dao.get_all()

    date_value = rv.date_heure.strftime("%Y-%m-%dT%H:%M") if rv.date_heure else ""

    return render_template("secretaire/modifierRendezVous.html", rv=rv, medecins=medecins, date_value=date_value)