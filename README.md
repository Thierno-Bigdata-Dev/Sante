# Sante - Votre Cabinet Médical de Nouvelle Génération 🏥

<div align="center">

![Python](https://img.shields.io/badge/Python-3.8%2B-blue?style=for-the-badge&logo=python)
![Flask](https://img.shields.io/badge/Flask-2.0%2B-green?style=for-the-badge&logo=flask)
![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Bêta-orange?style=for-the-badge)

</div>

---

<p align="center">
  <b>Une plateforme élégante et puissante pour simplifier la vie des médecins, secrétaires et patients.</b>
  <br>
  <sub>Design Glassmorphism • Architecture MVC • Flask • Python</sub>
</p>

---

## 📑 Table des Matières

*   [À Propos](#-à-propos)
*   [Fonctionnalités Détaillées](#-fonctionnalités-détaillées)
*   [Guide d'Implémentation](#-guide-dimplémentation--architecture)
*   [Démarrage Rapide](#-démarrage-rapide)
*   [Structure du Projet](#-structure-du-projet)
*   [Sécurité](#-sécurité-avancée)
*   [Stack Technique](#-stack-technique)

---

## 🤔 À Propos

**Sante** est une solution complète de gestion hospitalière conçue pour réduire la charge mentale des praticiens. Elle centralise la gestion des patients, des rendez-vous et des dossiers médicaux dans une interface unifiée et esthétique.

---

## ✨ Fonctionnalités Détaillées

### 🛡️ Espace Administration
Le centre de contrôle pour la gestion des ressources humaines et des accès.
*   **Tableau de Bord** : Vue d'ensemble avec statistiques en temps réel sur le personnel.
*   **Gestion du Personnel (CRUD)** :
    *   **Ajout** : Création de comptes Médecins et Secrétaires avec validation stricte.
    *   **Modification** : Mise à jour des informations (Nom, Contact, Spécialité) via des formulaires pré-remplis.
    *   **Suppression Sécurisée** : Protection d'intégrité empêchant la suppression d'un médecin lié à des dossiers médicaux actifs.
*   **Sécurité des Données** : Contrôle centralisé des accès et des rôles.

### 👩‍💼 Espace Secrétariat
Optimisé pour l'accueil et la gestion administrative des patients.
*   **Gestion des Patients** : Création de dossiers numérisés, recherche rapide et mise à jour.
*   **Planification** : Prise de rendez-vous intuitive et gestion du calendrier.
*   **Admissions** : Enregistrement des nouvelles admissions et orientation vers les services.
*   **Tableau de Bord** : Vue synthétique des rendez-vous du jour et des files d'attente.

### 👨‍⚕️ Espace Médecin
Un environnement calme et concentré pour le soin.
*   **Consultation Augmentée** :
    *   Saisie des symptômes, diagnostics et prescriptions.
    *   Accès immédiat à l'historique complet du patient.
*   **Dossier Médical Électronique (DME)** : Consultation sécurisée des antécédents.
*   **Statistiques Personnelles** : Suivi de l'activité (nombre de patients, types de pathologies).
*   **Réseau** : Outils de référencement pour orienter les patients vers des confrères spécialistes.

---

## 🛠️ Guide d'Implémentation & Architecture

Cette section détaille les méthodes spécifiques utilisées pour orchestrer les fonctionnalités clés.

### 1. Gestion de l'Authentification & Validation
Le fichier `Services/auth_service.py` centralise toute la logique de validation défensive.
*   **Méthodes Clés** :
    *   `validate_email_format(email)` : Regex stricte pour empêcher les injections et erreurs de saisie.
    *   `validate_phone_format(phone)` : Vérifie et formate les numéros (ex: supprime les espaces, vérifie indicatif Sénégal).
    *   `validate_password_strength(password)` : Impose min 8 caractères, 1 Maj, 1 Min, 1 Chiffre.

### 2. Mécanismes de Sécurité Critique ("Cross-Table Uniqueness")
Pour garantir qu'un email n'est utilisé nulle part ailleurs, nous interrogeons plusieurs DAO simultanément.
*   **Fichier** : `Controllers/adminControllers.py`
*   **Logique Implémentée (dans `ajoutMedecin` / `modifierMedecin`)** :
    ```python
    if medecin_dao.get_by_email(email) or \
       secretaire_dao.get_by_email(email) or \
       email == current_app.config['ADMIN_EMAIL']:
        # Blocage immédiat
    ```
    Cette condition composite assure le cloisonnement total des rôles.

### 3. Architecture Modulaire (Pattern DAO)
L'accès aux données est encapsulé pour maintenir le code propre et maintenable.
*   **Classes DAO** (`DAO/medecinDAO.py`, `DAO/secretaireDAO.py`) :
    *   `create(obj)` : Hache le mot de passe (`generate_password_hash`) et persiste l'objet.
    *   `get_by_email(email)` : Utilisé pour l'authentification et les vérifications d'unicité.
    *   `update(obj)` : Commit les changements effectués sur l'objet attaché à la session.
    *   `delete(id)` : Supprime l'objet par son ID.

### 4. Gestion des Erreurs & Intégrité (Suppression Sécurisée)
Nous prévenons les "dossiers orphelins" en capturant les erreurs SQL au niveau du contrôleur.
*   **Méthode** : `supprimer_medecin` dans `adminControllers.py`.
*   **Exception** :
    ```python
    try:
        medecin_dao.delete(id)
    except IntegrityError:
        # L'utilisateur reçoit un message explicatif au lieu d'une erreur 500
        flash("Impossible de supprimer... lié à des dossiers médicaux", "error")
    ```

---

## 🔒 Sécurité Avancée

La plateforme intègre des standards de sécurité élevés pour protéger les données sensibles :

1.  **Authentification Forte**
    *   Mots de passe chiffrés (Hachage cryptographique).
    *   Contrôle de complexité (8+ caractères, Maj/Min/Chiffre).

2.  **Intégrité des Données**
    *   **Unicité Globale des Emails** : Un email est unique sur toute la plateforme, empêchant les conflits de rôles (Admin/Médecin/Secrétaire).
    *   **Contraintes de Suppression** : Impossible de supprimer accidentellement des données liées (ex: un médecin avec des consultations).

3.  **Validation Stricte**
    *   Vérification des formats de téléphone (Standards Sénégalais +221).
    *   Validation regex des emails au niveau Backend et Frontend.

---

## 🚀 Démarrage Rapide

### 1. Installation
```bash
git clone https://github.com/votre-compte/Sante.git
cd Sante
python -m venv venv
# Windows: venv\Scripts\activate
# Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
```

### 2. Configuration
Créez un fichier `.env` (optionnel) ou configurez `config.py`. La base de données s'initialise automatiquement.

### 3. Lancement
```bash
python app.py
```
Accédez à `http://127.0.0.1:5000`.

### 🔑 Comptes de Démonstration (Admin)
*   **Login** : `admin`
*   **Password** : `admin123`
*(Les comptes Médecins et Secrétaires doivent être créés depuis l'interface Admin)*

---

## 📂 Structure du Projet

```mermaid
graph TD
    Root[Sante] --> App[app.py]
    Root --> Config[config.py]
    Root --> Mod[Modeles/]
    Root --> Cont[Controllers/]
    Root --> Views[templates/]
    Root --> Static[static/]
    
    Mod --> Med[medecinModele.py]
    Mod --> Sec[secretaireModele.py]
    
    Cont --> AdminC[adminControllers.py]
    Cont --> MedC[medecinControllers.py]
    
    Views --> AdminV[admin/]
    Views --> PublicV[public/]
```

---

## 💻 Stack Technique

| Layer | Technologie |
| :--- | :--- |
| **Backend** | Python 3.8+, Flask, SQLAlchemy |
| **Frontend** | HTML5, CSS3 (Glassmorphism), JavaScript |
| **Base de Données** | SQLite (Dev) / MySQL (Prod) |
| **Sécurité** | Werkzeug Security, CSRF Protection |

---

<p align="center">
  <i>Développé avec ❤️ pour améliorer la santé de demain.</i>
</p>
