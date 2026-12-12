"""Reproduce notebooks 03–05 from the supplied NSL-KDD CSV files."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.svm import LinearSVC

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
DROP = [
    "num_root", "srv_serror_rate", "srv_rerror_rate", "dst_host_srv_serror_rate",
    "dst_host_serror_rate", "dst_host_rerror_rate", "dst_host_srv_rerror_rate",
    "dst_host_same_srv_rate",
]


def prepare():
    train = pd.read_csv(ROOT / "KDDTrain+.csv").drop(columns=DROP)
    test = pd.read_csv(ROOT / "KDDTest+.csv").drop(columns=DROP)
    y_train = train.pop("class").ne("normal").to_numpy(dtype=int)
    y_test = test.pop("class").ne("normal").to_numpy(dtype=int)

    # Match notebook 03 exactly, including its shared category vocabulary.
    for col in ("protocol_type", "service", "flag"):
        encoder = LabelEncoder().fit(pd.concat([train[col], test[col]]))
        train[col] = encoder.transform(train[col])
        test[col] = encoder.transform(test[col])

    scaler = StandardScaler()
    scaled = scaler.fit_transform(train)
    x_test = scaler.transform(test)
    x_train, _, y_train, _ = train_test_split(
        scaled, y_train, test_size=0.2, random_state=42, stratify=y_train
    )
    return x_train, y_train, x_test, y_test, train.columns


def main():
    RESULTS.mkdir(exist_ok=True)
    x_train, y_train, x_test, y_test, columns = prepare()
    models = {
        "Logistic Regression": LogisticRegression(max_iter=1000, random_state=42),
        "Random Forest": RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1),
        "LinearSVC": LinearSVC(random_state=42, dual=False),
    }
    summary = [
        f"Train: KDDTrain+ (80%, stratified, seed 42, n={len(y_train)})",
        f"Test: KDDTest+ (n={len(y_test)}), positive class: attack (anomaly)",
        "Confusion matrices: actual rows, predicted columns, order [normal, attack]",
    ]
    for name, model in models.items():
        model.fit(x_train, y_train)
        pred = model.predict(x_test)
        cm = confusion_matrix(y_test, pred, labels=[0, 1])
        summary.extend([
            "-" * 30,
            f"Model: {name}",
            f"Accuracy: {accuracy_score(y_test, pred):.6f}",
            f"Precision: {precision_score(y_test, pred):.6f}",
            f"Recall: {recall_score(y_test, pred):.6f}",
            f"F1-Score: {f1_score(y_test, pred):.6f}",
            f"Confusion Matrix:\n{cm}",
        ])
        fig, ax = plt.subplots(figsize=(6, 5))
        sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", ax=ax,
                    xticklabels=["Normal", "Attaque"], yticklabels=["Normal", "Attaque"])
        ax.set(title=f"{name} · KDDTest+", ylabel="Classe réelle", xlabel="Prédiction")
        # Keep the existing file names for links to the results.
        stem = "SVM_(Linear)" if name == "LinearSVC" else name.replace(" ", "_")
        fig.tight_layout()
        fig.savefig(RESULTS / f"CM_{stem}.png")
        plt.close(fig)

    scores = models["Random Forest"].feature_importances_
    top = np.argsort(scores)[::-1][:15]
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.barh(columns[top], scores[top])
    ax.invert_yaxis()
    ax.set(title="Random Forest · 15 variables les plus importantes", xlabel="Importance")
    fig.tight_layout()
    fig.savefig(RESULTS / "feature_importance.png")
    plt.close(fig)

    report = "\n".join(summary) + "\n"
    (RESULTS / "metrics_summary.txt").write_text(report, encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
