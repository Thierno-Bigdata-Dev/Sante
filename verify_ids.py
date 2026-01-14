from app import create_app
from extensions import db
from Modeles.patients import Patient
from Modeles.medecinModele import Medecin

app = create_app()

with app.app_context():
    patients = Patient.query.all()
    medecins = Medecin.query.all()
    
    print("\n--- PATIENTS ---")
    for p in patients:
        print(f"ID: {p.id}, Nom: {p.prenom} {p.nom}, Matricule: {p.matricule}")
        
    print("\n--- MEDECINS ---")
    for m in medecins:
        print(f"ID: {m.id}, Nom: {m.prenom} {m.nom}")
