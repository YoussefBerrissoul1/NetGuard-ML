# 🎯 Projet IA - Détection d'Intrusions Réseau (NSL-KDD)

## 📝 Description

Ce projet implémente un système complet de détection d'intrusions réseau (IDS) en utilisant le Machine Learning sur le dataset NSL-KDD. Le projet est structuré du chargement des données jusqu'à la simulation de déploiement d'un modèle en production.

## Résultats sur KDDTest+

Les trois modèles ont été entraînés sur 80 % de KDDTrain+ et évalués sur les **22 544 connexions de KDDTest+**. La classe positive est l’attaque (`anomaly`).

| Modèle | Rappel des attaques | Précision des alertes |
|---|---:|---:|
| **Random Forest** | **62,29 %** | **96,79 %** |
| Régression logistique | 60,48 % | 92,37 % |
| LinearSVC | 60,14 % | 92,23 % |

Random Forest a détecté **7 994 des 12 833 attaques** et en a manqué 4 839. Sur ses **8 259 alertes**, 265 étaient de fausses alertes. Malgré la précision élevée, le modèle a laissé passer plus d’une attaque sur trois.

Les résultats proviennent des notebooks [04](04_modelisation.ipynb) et [05](05_evaluation_interpretation.ipynb) réexécutés avec Python 3.12 et scikit-learn 1.8.0. Le script [nsl_kdd_analysis.py](nsl_kdd_analysis.py) reproduit les étapes 03 à 05 à partir des CSV fournis. Exécutez `python nsl_kdd_analysis.py` pour régénérer les [scores](results/metrics_summary.txt), les matrices de confusion et le graphique des variables les plus importantes.

**Limites.** Le notebook 03 utilise les catégories des deux jeux pour ajuster les encodeurs, sans utiliser les étiquettes de test. NSL-KDD est un jeu de données ancien. Ces mesures ne permettent pas de prédire les performances sur un réseau actuel.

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

2. Les CSV sont déjà fournis. Le notebook 00 sert uniquement à les régénérer si vous disposez des fichiers ARFF.
3. Lancez l'environnement Jupyter :

   ```bash
   jupyter notebook
   ```

4. Avec les CSV fournis, exécutez les notebooks 01 à 06 dans l’ordre.
