import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import LinearSVC
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score, precision_score, recall_score, f1_score
import os

# Create an output directory for images
os.makedirs("results", exist_ok=True)

# 1. Loading the Data
print("Loading NSL-KDD Dataset...")
columns = (['duration','protocol_type','service','flag','src_bytes','dst_bytes','land','wrong_fragment','urgent','hot',
            'num_failed_logins','logged_in','num_compromised','root_shell','su_attempted','num_root','num_file_creations',
            'num_shells','num_access_files','num_outbound_cmds','is_host_login','is_guest_login','count','srv_count',
            'serror_rate','srv_serror_rate','rerror_rate','srv_rerror_rate','same_srv_rate','diff_srv_rate','srv_diff_host_rate',
            'dst_host_count','dst_host_srv_count','dst_host_same_srv_rate','dst_host_diff_srv_rate','dst_host_same_src_port_rate',
            'dst_host_srv_diff_host_rate','dst_host_serror_rate','dst_host_srv_serror_rate','dst_host_rerror_rate',
            'dst_host_srv_rerror_rate','attack','difficulty_level'])

df_train = pd.read_csv("KDDTrain+.txt", names=columns)

# Map attacks to categories for a broader view
attack_map = {
    'normal': 'normal',
    'neptune': 'dos', 'smurf': 'dos', 'pod': 'dos', 'teardrop': 'dos', 'land': 'dos', 'back': 'dos', 'apache2': 'dos', 'udpstorm': 'dos', 'processtable': 'dos', 'mailbomb': 'dos',
    'satan': 'probe', 'ipsweep': 'probe', 'portsweep': 'probe', 'nmap': 'probe', 'mscan': 'probe', 'saint': 'probe',
    'guess_passwd': 'r2l', 'ftp_write': 'r2l', 'imap': 'r2l', 'phf': 'r2l', 'multihop': 'r2l', 'warezmaster': 'r2l', 'warezclient': 'r2l', 'spy': 'r2l', 'xlock': 'r2l', 'xsnoop': 'r2l', 'snmpguess': 'r2l', 'snmpgetattack': 'r2l', 'httptunnel': 'r2l', 'sendmail': 'r2l', 'named': 'r2l',
    'buffer_overflow': 'u2r', 'loadmodule': 'u2r', 'rootkit': 'u2r', 'perl': 'u2r', 'sqlattack': 'u2r', 'xterm': 'u2r', 'ps': 'u2r'
}

df_train['attack_class'] = df_train['attack'].apply(lambda v: attack_map.get(v, "unknown"))
df_train['label'] = df_train['attack'].apply(lambda v: 0 if v == "normal" else 1) # 0 Normal, 1 Attack

print("\n--- Analyse Attendue (EDA) ---")
print(f"Nombre total d'échantillons: {df_train.shape[0]}")
print(f"Nombre de features: {df_train.shape[1] - 3}") # Excluding attack, attack_class, and difficulty_level
num_features = df_train.select_dtypes(include=[np.number]).columns.tolist()
cat_features = df_train.select_dtypes(include=['object']).columns.tolist()
print(f"Features numériques ({len(num_features)-2}): {num_features[:-2]}") # Exclude label, difficulty_level
print(f"Features catégorielles ({len(cat_features)-2}): {cat_features[:-2]}") # Exclude attack, attack_class

# Visualization: Proportion trafic normal / attaques
plt.figure(figsize=(6,4))
sns.countplot(x='label', data=df_train)
plt.title("Distribution des classes : Normal (0) vs Attaque (1)")
plt.savefig("results/class_distribution.png")
plt.close()

# Visualization: Types d'attaques
plt.figure(figsize=(8,5))
sns.countplot(x='attack_class', data=df_train, order=df_train['attack_class'].value_counts().index)
plt.title("Répartition des catégories d'attaques")
plt.savefig("results/attack_types.png")
plt.close()

# 2. Prétraitement
print("\nPrétraitement des données...")
# Drop target columns for X
X = df_train.drop(['attack', 'attack_class', 'label', 'difficulty_level'], axis=1)
y = df_train['label']

# Encoding Categorical Variables
X = pd.get_dummies(X, columns=['protocol_type', 'service', 'flag'])

# Optional: To speed up SVM (which is O(n^3) in worst case), we'll sample a subset of the data if it's too large, but let's try 20% train-test split first.
# Wait, df_train has 125973 rows, SVM will take forever. Let's sample down just for training, or use LinearSVC.
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42, stratify=y)

print(f"Taille de l'entraînement: {X_train.shape[0]}, Taille de test: {X_test.shape[0]}")

# Scaling
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# 3. Modélisation
models = {
    "Logistic Regression": LogisticRegression(max_iter=1000),
    "Random Forest": RandomForestClassifier(n_estimators=50, random_state=42), # 50 to be faster
    "SVM (Linear)": LinearSVC(C=1.0, random_state=42, dual=False) # LinearSVC is much faster than SVC for >10k samples
}

results = {}

for name, model in models.items():
    print(f"\nEntraînement de {name}...")
    model.fit(X_train_scaled, y_train)
    y_pred = model.predict(X_test_scaled)
    
    acc = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred)
    rec = recall_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred)
    cm = confusion_matrix(y_test, y_pred)
    
    results[name] = {"Accuracy": acc, "Precision": prec, "Recall": rec, "F1": f1, "CM": cm}
    
    # Save Confusion Matrix plot
    plt.figure(figsize=(5,4))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', xticklabels=['Normal', 'Attaque'], yticklabels=['Normal', 'Attaque'])
    plt.title(f"Matrice de Confusion: {name}")
    plt.ylabel('Vrai Label')
    plt.xlabel('Prédiction')
    plt.savefig(f"results/CM_{name.replace(' ', '_')}.png")
    plt.close()
    
    print(f"{name} - Accuracy: {acc:.4f}, Precision: {prec:.4f}, Recall: {rec:.4f}, F1: {f1:.4f}")

# Save results to a text file for reporting
with open("results/metrics_summary.txt", "w") as f:
    for name, metrics in results.items():
        f.write(f"Model: {name}\n")
        f.write(f"Accuracy: {metrics['Accuracy']:.4f}\n")
        f.write(f"Precision: {metrics['Precision']:.4f}\n")
        f.write(f"Recall: {metrics['Recall']:.4f}\n")
        f.write(f"F1-Score: {metrics['F1']:.4f}\n")
        f.write(f"Confusion Matrix:\n{metrics['CM']}\n")
        f.write("-" * 30 + "\n")

# Feature Importance from Random Forest
rf = models["Random Forest"]
importances = rf.feature_importances_
indices = np.argsort(importances)[::-1]
features = X.columns

plt.figure(figsize=(10,6))
plt.title("Top 20 des features les plus discriminantes (Random Forest)")
plt.bar(range(20), importances[indices][:20], align="center")
plt.xticks(range(20), [features[i] for i in indices][:20], rotation=90)
plt.tight_layout()
plt.savefig("results/feature_importance.png")
plt.close()

print("\nAnalyse terminée. Résultats sauvegardés dans le dossier 'results/'.")
