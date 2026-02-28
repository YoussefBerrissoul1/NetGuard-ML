# 🎯 Projet IA - Détection d'Intrusions Réseau (NSL-KDD)

## 📝 Description

Ce projet implémente un système complet de détection d'intrusions réseau (IDS) en utilisant le Machine Learning sur le dataset NSL-KDD. Le projet est structuré du chargement des données jusqu'à la simulation de déploiement d'un modèle en production.

## 📂 Structure du projet et ordre d'exécution

Le projet est divisé en plusieurs notebooks séquentiels. Il est **obligatoire** de les exécuter dans l'ordre :

1. `00_convert_to_csv.ipynb` : Lecture format ARFF vers CSV Pandas.
2. `01_comprehension_et_donnees.ipynb` : Bases cybersécurité, features.
3. `02_analyse_exploratoire.ipynb` : EDA, corrélations, comportement des attaques.
4. `03_preparation_donnees.ipynb` : Encodage, Scaler, split train/test.
5. `04_modelisation.ipynb` : Random Forest, LogReg, LinearSVC.
6. `05_evaluation_interpretation.ipynb` : Validation SOC, matrice confusion, ROC.
7. `06_deploiement_simulation.ipynb` : Déploiement et fonction `predict_traffic` de bout en bout.

## 🚀 Comment lancer le projet

1. Installez les librairies requises :

   ```bash
   pip install -r requirements.txt
   ```

2. Placez les fichiers NSL-KDD (`.arff`) dans ce même répertoire racine.
3. Lancez l'environnement Jupyter :

   ```bash
   jupyter notebook
   ```

4. Commencez par exécuter l'étape `00_convert_to_csv.ipynb` en premier.
