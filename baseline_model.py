import os
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, roc_auc_score, roc_curve, accuracy_score
import matplotlib.pyplot as plt

def evaluate_on_split(X, y, description):
    print("\n" + "="*50)
    print(f"EVALUATING: {description}")
    print("="*50)
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    print(f"Train shape: {X_train.shape}, Test shape: {X_test.shape}")
    
    # Scale features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Logistic Regression
    lr = LogisticRegression(random_state=42, max_iter=1000)
    lr.fit(X_train_scaled, y_train)
    lr_preds = lr.predict(X_test_scaled)
    lr_probs = lr.predict_proba(X_test_scaled)[:, 1]
    
    # Random Forest
    rf = RandomForestClassifier(random_state=42, n_estimators=100)
    rf.fit(X_train, y_train)
    rf_preds = rf.predict(X_test)
    rf_probs = rf.predict_proba(X_test)[:, 1]
    
    print("\nLogistic Regression:")
    print(f"  Accuracy: {accuracy_score(y_test, lr_preds):.4f}")
    print(f"  ROC AUC Score: {roc_auc_score(y_test, lr_probs):.4f}")
    
    print("\nRandom Forest:")
    print(f"  Accuracy: {accuracy_score(y_test, rf_preds):.4f}")
    print(f"  ROC AUC Score: {roc_auc_score(y_test, rf_probs):.4f}")
    
    return {
        "lr": (y_test, lr_probs),
        "rf": (y_test, rf_probs)
    }

def main():
    print("=" * 60)
    print("HEART DISEASE RISK PREDICTION - BASELINE MODEL ANALYSIS")
    print("=" * 60)
    
    data_path = "/home/jonvitale/Projects/health-data-science-game/heart.csv"
    if not os.path.exists(data_path):
        print(f"Error: {data_path} not found.")
        return
        
    df = pd.read_csv(data_path)
    print(f"Loaded raw dataset: {df.shape[0]} rows, {df.shape[1]} columns.")
    
    # Check duplicates
    duplicate_count = df.duplicated().sum()
    print(f"⚠ Duplicate rows detected: {duplicate_count} out of {len(df)} rows ({duplicate_count/len(df)*100:.1f}%)")
    
    # Eval 1: Leaked Raw Data
    X_raw = df.drop('target', axis=1)
    y_raw = df['target']
    raw_results = evaluate_on_split(X_raw, y_raw, "Raw Data (With Data Leakage via Duplicates)")
    
    # Eval 2: Cleaned Data
    df_clean = df.drop_duplicates()
    print(f"\nCleaned dataset: {df_clean.shape[0]} rows remaining.")
    X_clean = df_clean.drop('target', axis=1)
    y_clean = df_clean['target']
    clean_results = evaluate_on_split(X_clean, y_clean, "Clean Data (Duplicates Dropped)")
    
    # Plot ROC Curves
    plt.figure(figsize=(10, 8))
    
    # Raw Data Plotting
    y_test_raw_lr, probs_raw_lr = raw_results["lr"]
    y_test_raw_rf, probs_raw_rf = raw_results["rf"]
    fpr_raw_lr, tpr_raw_lr, _ = roc_curve(y_test_raw_lr, probs_raw_lr)
    fpr_raw_rf, tpr_raw_rf, _ = roc_curve(y_test_raw_rf, probs_raw_rf)
    
    plt.plot(fpr_raw_lr, tpr_raw_lr, label=f'LR - Leaked Raw (AUC = {roc_auc_score(y_test_raw_lr, probs_raw_lr):.3f})', linestyle='--', color='orange')
    plt.plot(fpr_raw_rf, tpr_raw_rf, label=f'RF - Leaked Raw (AUC = {roc_auc_score(y_test_raw_rf, probs_raw_rf):.3f})', linestyle='--', color='blue')
    
    # Clean Data Plotting
    y_test_clean_lr, probs_clean_lr = clean_results["lr"]
    y_test_clean_rf, probs_clean_rf = clean_results["rf"]
    fpr_clean_lr, tpr_clean_lr, _ = roc_curve(y_test_clean_lr, probs_clean_lr)
    fpr_clean_rf, tpr_clean_rf, _ = roc_curve(y_test_clean_rf, probs_clean_rf)
    
    plt.plot(fpr_clean_lr, tpr_clean_lr, label=f'LR - Cleaned (AUC = {roc_auc_score(y_test_clean_lr, probs_clean_lr):.3f})', color='darkorange', lw=2)
    plt.plot(fpr_clean_rf, tpr_clean_rf, label=f'RF - Cleaned (AUC = {roc_auc_score(y_test_clean_rf, probs_clean_rf):.3f})', color='navy', lw=2)
    
    plt.plot([0, 1], [0, 1], color='gray', linestyle=':', lw=1)
    plt.xlim([0.0, 1.0])
    plt.ylim([0.0, 1.05])
    plt.xlabel('False Positive Rate')
    plt.ylabel('True Positive Rate')
    plt.title('ROC Curves: Leaked Raw Data vs. Cleaned Dataset')
    plt.legend(loc="lower right")
    plt.grid(True)
    
    plot_path = "/home/jonvitale/Projects/health-data-science-game/baseline_roc_curve.png"
    plt.savefig(plot_path)
    print(f"\n✔ Comparison ROC Curves plot saved to: {plot_path}")
    
if __name__ == "__main__":
    main()
