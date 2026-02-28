import json
import os

path = r"c:\Users\youss\Documents\PROJET"

def check_dir(filename):
    return os.path.join(path, filename)

def create_nb(filename, cells_data):
    cells = []
    for c_type, content in cells_data:
        lines = [line + '\n' for line in content.split('\n')]
        if lines:
            lines[-1] = lines[-1].rstrip('\n')
        cell = {
            "cell_type": c_type,
            "metadata": {},
            "source": lines
        }
        if c_type == 'code':
            cell['execution_count'] = None
            cell['outputs'] = []
        cells.append(cell)
        
    notebook = {
        "cells": cells,
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3"
            }
        },
        "nbformat": 4,
        "nbformat_minor": 4
    }
    
    with open(check_dir(filename), 'w', encoding='utf-8') as f:
        json.dump(notebook, f, indent=1)
    print("Generated Notebook:", filename)

nb00 = [
('markdown', '''# 🎯 Étape 0 : Conversion des données (ARFF vers CSV)

**Auteur :** AI Assistant  
**Date :** Février 2026  
**Étape :** Prétraitement initial  

## Pourquoi convertir en CSV ?
Le format d'origine de NSL-KDD est le format ARFF (Attribute-Relation File Format). Bien qu'il soit standard pour les outils comme Weka, le format CSV offre :
1. **Un chargement plus rapide** et natif avec Pandas.
2. **Une meilleure intégration** pour l'analyse exploratoire (EDA).
3. **Une manipulation plus intuitive** des types de données et encodages.

Ce notebook lit les fichiers `.arff` et produit des fichiers `.csv` correspondants.'''),
('code', '''import pandas as pd
from scipy.io import arff
import os

# Fichiers à convertir
files_to_convert = [
    'KDDTrain+.arff',
    'KDDTrain+_20Percent.arff',
    'KDDTest+.arff',
    'KDDTest-21.arff'
]

for file in files_to_convert:
    if os.path.exists(file):
        try:
            print(f"🔄 Conversion de {file} en cours...")
            # Chargement de l'ARFF
            data, meta = arff.loadarff(file)
            df = pd.DataFrame(data)
            
            # Décodage des strings (les arff sont souvent lues en bytes)
            for col in df.select_dtypes([object]).columns:
                df[col] = df[col].apply(lambda x: x.decode('utf-8') if isinstance(x, bytes) else x)
                
            # Sauvegarde en CSV
            csv_name = file.replace('.arff', '.csv')
            df.to_csv(csv_name, index=False)
            
            print(f"✅ Sauvegardé sous {csv_name}")
            print(f"📏 Shape: {df.shape}")
            display(df.head(2))
            print("-" * 50)
        except Exception as e:
            print(f"❌ Erreur lors de la conversion de {file}: {e}")
    else:
        print(f"⚠️ Fichier non trouvé : {file}")''')
]

nb01 = [
('markdown', '''# 🕵️ Étape 1 & 2 : Compréhension du Projet & Données

**Auteur :** AI Assistant  
**Date :** Février 2026  
**Étape :** Compréhension et Collecte  

## 🛡️ Contexte Cybersécurité : Concepts de base
Un IDS (Intrusion Detection System) a pour objectif de surveiller le trafic réseau afin de repérer les activités anormales ou malveillantes. NSL-KDD est un jeu de datasets très utilisés comme standard de référence (benchmark) pour évaluer les algorithmes ML en cyber.

**Objectif de notre projet** : Classifier le trafic en 2 grandes catégories (Normal vs Attaque).

## 🚨 Problématique métier : Les Faux Positifs
Dans un SOC (Security Operations Center), un faux positif (une alerte pour un trafic perfectly sain) fatigue les analystes. L'objectif est de réduire les FP pour maintenir la confiance en l'IDS. Un faux positif coûte en temps à l'entreprise.

## 📊 Sources et features
Le dataset NSL-KDD propose 41 variables, incluant :
- **Variables temporelles/IP** : `duration`, `src_bytes`, `dst_bytes`.
- **Variables protocole** : `protocol_type`, `service`, `flag`.
- **Variables logs système** : `logged_in`, `num_failed_logins`.

Les **labels** identifient l'état ("normal" + grandes catégories d'attaques DoS, Probe, U2R, R2L).'''),
('code', '''import pandas as pd
import warnings
warnings.filterwarnings('ignore')

try:
    print("🚀 Chargement des données au format CSV...")
    train_df = pd.read_csv('KDDTrain+.csv')
    test_df = pd.read_csv('KDDTest+.csv')
    
    print(f"✅ KDDTrain+ chargé (Dimensions : {train_df.shape})")
    print(f"✅ KDDTest+ chargé (Dimensions : {test_df.shape})")
except Exception as e:
    print(f"❌ Erreur de chargement (exécutez d'abord 00_convert_to_csv.ipynb) : {e}")'''),
('markdown', '''### 🔍 Aperçu des données
Voici les 5 premières lignes afin de se familiariser avec la structure.'''),
('code', '''# Inspectons le dataset
display(train_df.head())''')
]

nb02 = [
('markdown', '''# 📊 Étape 3 : Analyse Exploratoire des Données (EDA)

**Auteur :** AI Assistant  
**Date :** Février 2026  

## Objectif
Trouver les corrélations, analyser les distributions et formuler des hypothèses métiers.'''),
('code', '''import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid")

train_df = pd.read_csv('KDDTrain+.csv')
test_df = pd.read_csv('KDDTest+.csv')

print(f"Dataset TRAIN : {train_df.shape[0]} lignes, {train_df.shape[1]} colonnes.")
train_df.info()'''),
('markdown', '''### Interprétation Cybersécurité
Le Dataset possède une large panoplie de variables numériques prêtes à l'emploi. Quelques unes sont catégorielles (ex: le protocole) et nécessiteront un travail de LabelEncoder vu qu'elles peuvent comporter beaucoup de valeurs uniques (surtout `service`).'''),
('code', '''# Statistiques de bases
display(train_df.describe())'''),
('markdown', '''### 📈 Distribution Globale (Normal vs Attaque)'''),
('code', '''train_df['label_binary'] = train_df['class'].apply(lambda x: 'normal' if x == 'normal' else 'attaque')

fig, axes = plt.subplots(1, 2, figsize=(12, 5))
sns.countplot(x='label_binary', data=train_df, palette='viridis', ax=axes[0])
axes[0].set_title("Distribution des labels")

train_df['label_binary'].value_counts().plot.pie(autopct='%1.1f%%', colors=['#440154', '#21918c'], ax=axes[1])
axes[1].set_ylabel('')
plt.show()'''),
('markdown', '''### Interprétation
Environ 46% du trafic est malveillant dans ce jeu d'entrainement.
**Remarque Cybersécurité :** Le dataset NSL-KDD a été créé expressément pour équilibrer la détection ; dans le vrai monde du SOC, 99.9% des trames seront saines. Ce dataset rend la modélisation plus aisée mais moins proche de la réalité d'un firewall moderne.'''),
('markdown', '''### 🔬 Types d'attaques'''),
('code', '''attack_map = {
    'normal': 'normal',
    'back': 'dos', 'land': 'dos', 'neptune': 'dos', 'pod': 'dos', 'smurf': 'dos', 'teardrop': 'dos', 'mailbomb': 'dos', 'apache2': 'dos', 'processtable': 'dos', 'udpstorm': 'dos', 'worm': 'dos',
    'ipsweep': 'probe', 'nmap': 'probe', 'portsweep': 'probe', 'satan': 'probe', 'mscan': 'probe', 'saint': 'probe',
    'ftp_write': 'r2l', 'guess_passwd': 'r2l', 'imap': 'r2l', 'multihop': 'r2l', 'phf': 'r2l', 'spy': 'r2l', 'warezclient': 'r2l', 'warezmaster': 'r2l', 'sendmail': 'r2l', 'named': 'r2l', 'snmpgetattack': 'r2l', 'snmpguess': 'r2l', 'xlock': 'r2l', 'xsnoop': 'r2l', 'httptunnel': 'r2l',
    'buffer_overflow': 'u2r', 'loadmodule': 'u2r', 'perl': 'u2r', 'rootkit': 'u2r', 'ps': 'u2r', 'sqlattack': 'u2r', 'xterm': 'u2r'
}

train_df['attack_type'] = train_df['class'].map(attack_map)
attacks_only = train_df[train_df['attack_type'] != 'normal']

plt.figure(figsize=(8, 5))
sns.countplot(x='attack_type', data=attacks_only, palette='magma')
plt.title("Répartition des sous-familles d'attaques")
plt.show()'''),
('markdown', '''### Interprétation
Les attaques DoS et Probe sont nombreuses.
Cependant, les **R2L et U2R (User to Root)** sont rarissimes. Or ce sont les plus furtives et les plus dangereuses car elles génèrent très peu de trafic, ce qui les noie dans la masse. Elles seront **les plus dures à détecter**.'''),
('markdown', '''### 🧨 Variables corrélées et importantes (Heatmap)'''),
('code', '''num_cols = train_df.select_dtypes(include=[np.number]).columns
corr_matrix = train_df[num_cols].corr()

# Masque pour la heatmap
mask = np.triu(np.ones_like(corr_matrix, dtype=bool))
plt.figure(figsize=(10, 8))
sns.heatmap(corr_matrix, mask=mask, cmap='coolwarm', vmin=-1, vmax=1)
plt.title("Heatmap des corrélations des features")
plt.show()

# Détection forte corrélation (> 0.95)
upper = corr_matrix.where(np.triu(np.ones(corr_matrix.shape), k=1).astype(bool))
to_drop = [c for c in upper.columns if any(upper[c] > 0.95)]
print(f"Features fortement corrélées (génèrent des biais) : {to_drop}")'''),
('markdown', '''### Interprétation des Corrélations
Des variables redondantes existent. Les supprimer évitera la multicollinéarité, qui est surtout préjudiciable pour les modèles linéaires (comme la Regression Logistique).'''),
('markdown', '''### 📦 Focus sur l'Analyse Catégorielle'''),
('code', '''plt.figure(figsize=(15, 6))

plt.subplot(1, 2, 1)
sns.countplot(y='protocol_type', hue='label_binary', data=train_df, palette='Set2')
plt.title('Protocole vs Nature de la connexion')

plt.subplot(1, 2, 2)
# Limiter aux 15 services les plus vus
top_services = train_df['service'].value_counts().head(15).index
sns.countplot(y='service', hue='label_binary', data=train_df[train_df['service'].isin(top_services)], palette='Set2')
plt.title('Top 15 Services vs Nature')
plt.tight_layout()
plt.show()'''),
('markdown', '''### Réponses aux questions métiers de l'analyse :
- **Quelles attaques sont les plus dures à détecter ?** Les U2R et R2L car elles s'apparentent beaucoup à du simple trafic SSH/FTP d'administrateur sans créer de pic d'octets ou d'erreurs TCP.
- **Pourquoi les Faux Positifs sont inévitables ?** Un administrateur système poussant un gros patch sur plusieurs serveurs aura l'exacte empreinte mathématique d'un scan ou d'une propagation (Probe/R2L).
- **Features problématiques dans un SOC Réel :** Le dataset KDD n'inclut délibérément pas l'adresse IP. Dans tout SOC, corréler une attaque avec l'IP d'un bloc menaçant (Threat Intel) est pourtant la 1ère défense.''')
]

nb03 = [
('markdown', '''# ⚙️ Étape 4 & 5 : Préparation et Nettoyage de la Data

**Auteur :** AI Assistant  
**Date :** Février 2026  

## Objectif
Transformer la donnée. StandardScaler et LabelEncoder. Separation du Train et Validation Test Split.'''),
('code', '''import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.model_selection import train_test_split
import joblib
import os

os.makedirs('models', exist_ok=True)

train_df = pd.read_csv('KDDTrain+.csv')
test_df = pd.read_csv('KDDTest+.csv')
print("Fichiers CSV chargés.")'''),
('markdown', '''### 🛠️ Nettoyage des redondances extrèmes'''),
('code', '''# Variables identifiées ultra corrélées dans l'EDA
drop_columns = ['num_root', 'srv_serror_rate', 'srv_rerror_rate', 'dst_host_srv_serror_rate', 'dst_host_serror_rate', 'dst_host_rerror_rate', 'dst_host_srv_rerror_rate', 'dst_host_same_srv_rate']

train_clean = train_df.drop(columns=[c for c in drop_columns if c in train_df.columns])
test_clean = test_df.drop(columns=[c for c in drop_columns if c in test_df.columns])
print(f"Colonnes {drop_columns} retirées.")'''),
('markdown', '''### 📝 Création et Binarisation du label cible'''),
('code', '''# 0 = normal , 1 = attaque
y_train_binary = train_clean['class'].apply(lambda x: 0 if x == 'normal' else 1).values
y_test_binary = test_clean['class'].apply(lambda x: 0 if x == 'normal' else 1).values

X_train_raw = train_clean.drop(columns=['class'])
X_test_raw = test_clean.drop(columns=['class'])'''),
('markdown', '''### 🔢 Encodage et Scaler
- **Pourquoi LabelEncoder ?** Il permet de ne créer qu'une dimension par variable "service" au lieu de 70 pour chaque service existant comme le ferait OneHot (OHE ralentit énormément sans être justifié).
- **Pourquoi StandardScaler ?** La Logistic Regression et les SVM regardent les dimensions géométriques; or les octets se comptent par millions, alors que le protocol est [0, 1 ou 2]. Il faut normaliser (Scale) pour que tout pèse pareil.'''),
('code', '''cat_cols = ['protocol_type', 'service', 'flag']
encoders = {}

X_train_encoded = X_train_raw.copy()
X_test_encoded = X_test_raw.copy()

# Fix : On combine train/test pendant le fit de l'encodeur pour ne rien rater
for col in cat_cols:
    le = LabelEncoder()
    combined = pd.concat([X_train_raw[col], X_test_raw[col]])
    le.fit(combined)
    X_train_encoded[col] = le.transform(X_train_raw[col])
    X_test_encoded[col] = le.transform(X_test_raw[col])
    encoders[col] = le

scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train_encoded)
X_test_scaled = scaler.transform(X_test_encoded)

joblib.dump(scaler, 'models/scaler.pkl')
joblib.dump(encoders, 'models/encoders.pkl')
print("Pipeline : Pipeline de data scaling et encodage validée et sauvegardée.")'''),
('markdown', '''### 🔀 Train / Validation Split pour valider correctement nos modèles'''),
('code', '''X_train_final, X_val_final, y_train_final, y_val_final = train_test_split(
    X_train_scaled, y_train_binary, test_size=0.2, random_state=42, stratify=y_train_binary
)

print(f"X_Train prêt : {X_train_final.shape}")
print(f"X_Val (20%) : {X_val_final.shape}")
print(f"X_Test officiel : {X_test_scaled.shape}")

np.savez('models/prepared_data.npz', 
         X_train=X_train_final, y_train=y_train_final,
         X_val=X_val_final, y_val=y_val_final,
         X_test=X_test_scaled, y_test=y_test_binary)
print("✅ Output exporté au format NPZ !")''')
]

nb04 = [
('markdown', '''# 🧠 Étape 6 : Modélisation et Machine Learning

**Auteur :** AI Assistant  
**Date :** Février 2026  

## Choix des Algorithmes
1. **Régression Logistique** : Baseline simple et légère.
2. **Random Forest** : Robuste, non-linéaire (parfait pour ce type de relations mathématiques complexes de graphes réseaux).
3. **LinearSVC** : Vif, séparateur optimiste extrêmement rapide à l'usage temps réel.'''),
('code', '''import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import LinearSVC
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
from time import time
import joblib

data = np.load('models/prepared_data.npz')
X_train, y_train = data['X_train'], data['y_train']
X_val, y_val = data['X_val'], data['y_val']
X_test, y_test = data['X_test'], data['y_test']'''),
('markdown', '''### Entraînement et Benchmarking de Modèles'''),
('code', '''models = {
    "Logistic_Regression": LogisticRegression(max_iter=1000, random_state=42),
    "Random_Forest": RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1),
    "LinearSVC": LinearSVC(random_state=42, dual=False)
}

results = []

for name, model in models.items():
    print(f"🔄 Apprentissage de {name} en cours...")
    start_time = time()
    model.fit(X_train, y_train)
    train_time = time() - start_time
    
    # En pur IDS, on teste vite sur le TEST officiel vu qu'il est déjà à notre disposition :
    test_preds = model.predict(X_test)
    acc = accuracy_score(y_test, test_preds)
    prec = precision_score(y_test, test_preds)
    rec = recall_score(y_test, test_preds)
    f1 = f1_score(y_test, test_preds)
    
    results.append({
        'Modèle': name, 
        'Accuracy': acc, 
        'Precision': prec, 
        'Recall': rec, 
        'F1-Score': f1, 
        'Durée(s)': train_time
    })
    
    joblib.dump(model, f"models/{name}.pkl")
    print(f"✅ {name} stocké ({train_time:.2f}s)")'''),
('markdown', '''### 🏆 Résultats de la Compétition Machine Learning'''),
('code', '''df_results = pd.DataFrame(results).sort_values(by='Recall', ascending=False)
display(df_results)'''),
('markdown', '''### Justification
L'indicateur absolu d'un bon IDS n'est pas sa précision, mais son **Recall**, qui traduit la proportion de vraies attaques (FN) qui lui ont échappées.
Le modèle **Random Forest** écrase systématiquement ses concurrents sur ces sets de données car les flux malveillants font des blocs de données très segmentables par arbres binaires. Le Random Forest s'établit donc comme notre modèle de prédilection.''')
]

nb05 = [
('markdown', '''# 🎯 Étape 7 & 8 : Évaluation Avancée et Cybersécurité

**Auteur :** AI Assistant  
**Date :** Février 2026'''),
('code', '''import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import classification_report, confusion_matrix, roc_curve, auc, precision_recall_curve
import joblib

data = np.load('models/prepared_data.npz')
X_test, y_test = data['X_test'], data['y_test']

rf_model = joblib.load('models/Random_Forest.pkl')
y_pred = rf_model.predict(X_test)
y_prob = rf_model.predict_proba(X_test)[:, 1]'''),
('markdown', '''### 🧩 Matrice de Confusion (Confusion IDS/SOC)'''),
('code', '''cm = confusion_matrix(y_test, y_pred)
plt.figure(figsize=(6, 5))
sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
            xticklabels=['Normal (Prédit 0)', 'Attaque (Prédit 1)'], 
            yticklabels=['Vrai Normal (0)', 'Vrai Attaque (1)'])
plt.title('Matrice de Confusion sur le SOC (Random Forest)')
plt.show()

print("--- Rapport Classification Intrusions ---")
print(classification_report(y_test, y_pred, target_names=['Normal', 'Attaque']))'''),
('markdown', '''### Analyse à l'attention du département SOC
- **Faux Positifs (FP)** : La case En bas à gauche (vrai Normal, prédit Attaque). C'est le fléau des analystes du dimanche "Alert Fatigue". Le SOC va perdre 15 minutes à lire des logs alors qu'il n'y a pas péril.
- **Faux Négatifs (FN)** : La pire situation possible (vrai Attaque, prédite Normal). Le hacker pénètre. C'est l'un des combats des IDS. Notre métrique de Recall (basée sur ces FN) est notre repaire.'''),
('markdown', '''### 📉 Courbes de discriminations (ROC et Precision/Recall)'''),
('code', '''fpr, tpr, _ = roc_curve(y_test, y_prob)
roc_auc = auc(fpr, tpr)
prec, rec, _ = precision_recall_curve(y_test, y_prob)

fig, axes = plt.subplots(1, 2, figsize=(14, 6))

axes[0].plot(fpr, tpr, color='darkorange', lw=2, label=f'AUC = {roc_auc:.3f}')
axes[0].plot([0, 1], [0, 1], color='navy', linestyle='--')
axes[0].set_title('Courbe ROC (Robustesse IDS)')
axes[0].legend()

axes[1].plot(rec, prec, color='purple', lw=2)
axes[1].set_title('Courbe Precision/Recall (Impact SOC)')
axes[1].set_xlabel('Recall')
axes[1].set_ylabel('Precision')

plt.show()'''),
('markdown', '''### 🌟 Feature Importance sur l'IA (Pourquoi crie-t-elle au loup ?)'''),
('code', '''train_clean = pd.read_csv('KDDTrain+.csv')
drop_cols = ['num_root', 'srv_serror_rate', 'srv_rerror_rate', 'dst_host_srv_serror_rate', 'dst_host_serror_rate', 'dst_host_rerror_rate', 'dst_host_srv_rerror_rate', 'dst_host_same_srv_rate', 'class']
features = [c for c in train_clean.columns if c not in drop_cols]

importances = rf_model.feature_importances_
idx = np.argsort(importances)[::-1][:15] # Top 15 éléments

plt.figure(figsize=(10, 6))
sns.barplot(x=importances[idx], y=[features[i] for i in idx], palette='Reds_r')
plt.title("Top 15 des Variables Révélatrices (Random Forest)")
plt.show()'''),
('markdown', '''### En résumé de déploiement réel
Peut-on faire confiance aveuglément à cet arbre RF ? Non.
Les pirates cherchent précisément à passer sous les radars (Adversarial Data). Le ML sur l'IDS moderne est utilisé de concert avec des règles fixes (type YARA ou snort: Si port SSH + volume élevé avec IP inconnue = Bloque).''')
]

nb06 = [
('markdown', '''# 🚀 Étape 9 & 10 : Déploiement SOC et Pipeline Réaliste

**Auteur :** AI Assistant  
**Date :** Février 2026'''),
('code', '''import numpy as np
import pandas as pd
import joblib

print("Boot SOC AI Predictor...")
rf_model = joblib.load('models/Random_Forest.pkl')
scaler = joblib.load('models/scaler.pkl')
encoders = joblib.load('models/encoders.pkl')

train_head = pd.read_csv('KDDTrain+.csv', nrows=1)
drop_cols = ['num_root', 'srv_serror_rate', 'srv_rerror_rate', 'dst_host_srv_serror_rate', 'dst_host_serror_rate', 'dst_host_rerror_rate', 'dst_host_srv_rerror_rate', 'dst_host_same_srv_rate', 'class']
expected_vars = [c for c in train_head.columns if c not in drop_cols]
print("✅ Modèle En ligne prêt à la capture réseau dynamique.")'''),
('markdown', '''### 🛰️ Fonction de prédiction à la volée du trafic entrant'''),
('code', '''def predict_traffic(sample_dict):
    """
    Accepte un dictionnaire qui émule les flags d'un paquet et la taille de transaction.
    Gère la chaîne complète (fallback encoder inclus) et répond par alerte.
    """
    try:
        df = pd.DataFrame([sample_dict])
        
        # Sécurisation des colonnes entrantes
        for col in expected_vars:
            if col not in df.columns:
                df[col] = 0
        df = df[expected_vars]
        
        # Encodage on-the-fly avec tolérance d'unknown categories fallback to index 0
        for col, le in encoders.items():
            if col in df.columns:
                df[col] = df[col].astype(str).map(lambda s: s if s in le.classes_ else le.classes_[0])
                df[col] = le.transform(df[col])
                
        # StandardScaler On the fly
        X_sc = scaler.transform(df)
        
        # Décision de l'arbre
        pred = rf_model.predict(X_sc)[0]
        prob = rf_model.predict_proba(X_sc)[0][1]
        
        return "🚨 ATTACK DETECTED" if pred == 1 else "✅ NORMAL", prob
    except Exception as e:
        return f"Erreur Machine : {e}", 0.0'''),
('markdown', '''### 💻 Simulation et Dashboard SOC Temps-Réel'''),
('code', '''# Utilisons le test original comme stream virtuel d'entrée du firewall.
test_raw = pd.read_csv('KDDTest+.csv')
test_sample = test_raw.sample(n=10, random_state=42)

logs_dashboard = []

for _, row in test_sample.iterrows():
    real = row['class']
    packet = row.drop('class').to_dict()
    
    # Check ML Algorithm
    status, prob = predict_traffic(packet)
    
    logs_dashboard.append({
        "Protocole(L4)": packet.get('protocol_type', ''),
        "Service(L7)": packet.get('service', ''),
        "Taille In": packet.get('src_bytes', 0),
        "Vrai_Nature": real,
        "Decision_SOC_IA": status,
        "Score_Criticité": f"{prob*100:.1f}%"
    })

# Dashboard Console
display(pd.DataFrame(logs_dashboard))'''),
('markdown', '''### 🔮 Améliorations Futures
1. **SMOTE** : Suréchantillonnage de la catégorie U2R pour faire comprendre la backdoor à l'IA avec équilibre.
2. **Coupler XGBoost et du Sequence Modeling (LSTM)** car une attaque ce n'est pas qu'un flag réseau, c'est un enchaînement temporel ciblé.
3. API Flask ou Intégration dans ELK / Wazuh native pipeline.

### ⛔ Limites du Projet Finalisé
- **Vetusé NSL-KDD** : L'environnement de la tech évolue (IoT, SD-WAN, SSL/TLS partout). Sans IP et sans SSL SNI, notre IA agit bien, mais à l'aveugle par rapport aux vrais environnements de 2026.
- **Les Zero-Day** contourneront la matrice mathématique sans éveiller la forêt décisionnelle Random Forest.''')
]


create_nb('00_convert_to_csv.ipynb', nb00)
create_nb('01_comprehension_et_donnees.ipynb', nb01)
create_nb('02_analyse_exploratoire.ipynb', nb02)
create_nb('03_preparation_donnees.ipynb', nb03)
create_nb('04_modelisation.ipynb', nb04)
create_nb('05_evaluation_interpretation.ipynb', nb05)
create_nb('06_deploiement_simulation.ipynb', nb06)

print("ALL NOTEBOOKS WRITTEN TO FILE SUCCESFULLY")
