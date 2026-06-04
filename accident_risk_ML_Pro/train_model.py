import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, confusion_matrix
import joblib
import matplotlib.pyplot as plt
import seaborn as sns


# Load dataset
df = pd.read_csv("D:\\clg project\\program\\accident_risk_ML\\accident_risk_ML_PRO\\accident_risk_dataset_5555.csv")

X = df.drop("risk", axis=1)
y = df["risk"]

# Split data
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)

# Train model
model = RandomForestClassifier(n_estimators=100)
model.fit(X_train, y_train)

# Predictions
y_pred = model.predict(X_test)

# Accuracy
accuracy = accuracy_score(y_test, y_pred)
print("Accuracy:", accuracy)

# Save accuracy
with open("accuracy.txt", "w") as f:
    f.write(str(round(accuracy * 100, 2)))

# Confusion Matrix
cm = confusion_matrix(y_test, y_pred)

plt.figure()
sns.heatmap(cm, annot=True, fmt="d")
plt.title("Confusion Matrix")
plt.xlabel("Predicted")
plt.ylabel("Actual")
plt.savefig("static/confusion_matrix.png")

# Risk Distribution Graph
df["risk"].value_counts().plot(kind='bar')
plt.title("Risk Distribution")
plt.savefig("static/risk_distribution.png")

# Save model
joblib.dump(model, "model.pkl")

print("Training complete!")

from sklearn.metrics import classification_report
import pandas as pd

# After prediction
report = classification_report(y_test, y_pred, output_dict=True)

# Convert to DataFrame
report_df = pd.DataFrame(report).transpose()
report_df.to_csv("static/classification_report.csv")

print("Classification report saved!")