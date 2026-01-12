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
*   [Fonctionnalités](#-fonctionnalités)
*   [Démarrage Rapide](#-démarrage-rapide)
*   [Structure du Projet](#-structure-du-projet)
*   [Stack Technique](#-stack-technique)
*   [Contribuer](#-contribuer)
*   [Licence](#-licence)

---

## 🤔 À Propos

**Sante** n'est pas juste un autre logiciel médical. C'est une réponse à la complexité des outils traditionnels. Nous avons conçu une interface **"Design First"** qui réduit la charge mentale des praticiens et améliore l'expérience patient.

### Pourquoi Sante ?
*   **Zero-Training** : Interface intuitive, aucune formation requise.
*   **Performance** : Léger, rapide et efficace.
*   **Esthétique** : Un design moderne qui fait plaisir à voir au quotidien.

---

## Espace Utilisateur

### 👨‍⚕️ Pour les Médecins
*   **Tableau de Bord Personnel** : Vue claire sur vos consultations du jour.
*   **Consultation Augmentée** : Saisie rapide, accès immédiat aux antécédents.
*   **Réseau** : Module de référencement pour recommander des confrères.

### 👩‍💼 Pour les Secrétaires
*   **Planning Intelligent** : Gestion des RDV en temps réel.
*   **Gestion Patient** : Création et mise à jour des dossiers en quelques clics.

### 🌍 Pour les Patients
*   **Prise de RDV simplifiée** : Accessible depuis n'importe quel appareil.
*   **Transparence** : Informations claires sur les praticiens.

### 🔒 Sécurité & Admin
*   **Contrôle d'accès** : Gestion fine des rôles (Admin, Médecin, Secrétaire).
*   **Audit** : Traçabilité des actions sensibles.
*   **Chiffrement** : Mots de passe sécurisés (Scrypt).

---

## 🚀 Démarrage Rapide

Lancez le projet sur votre machine en moins de 2 minutes.

### 1. Cloner le projet
```bash
git clone https://github.com/votre-compte/Sante.git
cd Sante
```

### 2. Installer les dépendances
```bash
# Windows
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Lancer l'application
```bash
python app.py
```
Ouvrez votre navigateur sur `http://127.0.0.1:5000`.

> **Note** : La base de données s'initialise automatiquement au premier lancement.

### 🔑 Identifiants de Démonstration (Admin)
*   **URL** : `/admin/connexionAdmin`
*   **User** : `admin`
*   **Pass** : `admin123`

---

## 📂 Structure du Projet

```mermaid
graph TD
    A[Sante] --> B[Controllers]
    A --> C[Modeles]
    A --> D[templates]
    A --> E[static]
    B --> B1[adminControllers.py]
    B --> B2[medecinControllers.py]
    C --> C1[medecinModele.py]
    C --> C2[patientModele.py]
    D --> D1[admin/]
    D --> D2[public/]
```

*   `Controllers/` : Routes et logique applicative.
*   `Modeles/` : Structures de données (Classes Python).
*   `DAO/` : Gestion de la base de données (Data Access Objects).
*   `templates/` : Vues HTML (Jinja2).
*   `static/` : Assets (CSS, JS, Images).

---

## 💻 Stack Technique

| Composant | Technologie |
| :--- | :--- |
| **Backend** | Python, Flask, SQLAlchemy |
| **Frontend** | HTML5, CSS3 (Vanilla), JavaScript |
| **Base de Données** | SQLite (Dev) / MySQL (Prod) |
| **Sécurité** | CSRF, Werkzeug Security |

---

## 🤝 Contribuer

Les contributions sont ouvertes ! 

1.  Forkez le projet 🍴
2.  Créez votre branche (`git checkout -b feature/AmazingFeature`)
3.  Commitez vos changements (`git commit -m 'Add some AmazingFeature'`)
4.  Pushez (`git push origin feature/AmazingFeature`)
5.  Ouvrez une Pull Request 📬

---

## 📄 Licence

Distribué sous la licence MIT. Voir `LICENSE` pour plus d'informations.

---

<p align="center">
  <i>Développé avec ❤️ par l'équipe Sante</i>
</p>
