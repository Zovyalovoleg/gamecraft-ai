"""Створює notebook-версію прототипу (без виконаних output-ів)."""
import json
from pathlib import Path

BASE = Path(r"C:\Users\broyl\Documents\gamecraft-ai")
OUT = BASE / "notebooks" / "gamecraft_ai_prototype.ipynb"
OUT.parent.mkdir(parents=True, exist_ok=True)


def md(text):
    return {"cell_type": "markdown", "metadata": {}, "source": text.splitlines(keepends=True)}


def code(text):
    return {"cell_type": "code", "execution_count": None, "metadata": {},
            "outputs": [], "source": text.splitlines(keepends=True)}


cells = [
    md("""# GameCraft AI — прототип компонента штучного інтелекту

Практична робота 6. Прототип класифікує рівень навчального ризику студента
(low / medium / high) за 12 ознаками навчальної активності та формує
рекомендацію щодо складності наступного завдання.

Залежності: `pandas`, `numpy`, `scikit-learn`, `matplotlib`.
"""),

    md("""## 1. Підготовка даних

Дані генеруються функцією `generate_dataset()` з модуля `prototype.py`
(800 записів, фіксований `random_state=42`). Набір синтетичний, але внутрішньо
узгоджений: усі ознаки будуються навколо латентної «академічної стійкості»,
тому класи частково перетинаються, як у реальних даних.
"""),

    code("""import sys
from pathlib import Path

import pandas as pd
import numpy as np

sys.path.insert(0, str(Path.cwd().parent / "prototype"))
import prototype as gc

df = gc.generate_dataset()
print("Розмір набору:", df.shape)
print("Розподіл класів:")
print(df["risk_level"].value_counts())
df.head()"""),

    md("""## 2. Навчання моделі

Використовується `RandomForestClassifier` (350 дерев, `max_depth=8`,
`min_samples_leaf=4`, `class_weight='balanced'`) та стратифікований поділ
75/25.
"""),

    code("""model, X_train, X_test, y_train, y_test = gc.train_model(df)
metrics, y_pred = gc.evaluate(model, X_test, y_test)

print("Accuracy:", metrics["accuracy"])
print("Macro F1:", metrics["macro_f1"])
print()
print(pd.DataFrame(metrics["classification_report"]).T.round(3))
print()
print("Confusion matrix (low/medium/high):")
print(np.array(metrics["confusion_matrix"]))"""),

    md("""### Інтерпретація

Accuracy ≈ 0,74 та macro-F1 ≈ 0,75 на синтетичних даних із навмисним
перекриттям класів. Найвищий recall має клас `high` — модель схильна радше
завищити ризик, ніж пропустити студента, якому потрібна допомога.

## 3. Тестування на контрольних прикладах
"""),

    code("""cases = gc.evaluate_test_cases(model)
cases[["case", "expected", "predicted", "confidence", "correct", "recommended_action"]]"""),

    md("""## 4. Важливість ознак

Найбільший внесок у рішення мають дисципліна подань (`submission_rate`),
середня оцінка практичних робіт (`assignment_avg`) і кількість прострочених
подань (`late_submissions`).
"""),

    code("""import matplotlib.pyplot as plt

imp = pd.Series(model.feature_importances_, index=gc.FEATURES).sort_values()
imp.plot.barh(figsize=(7, 5), color="#3b6ea5")
plt.xlabel("Внесок ознаки")
plt.title("Важливість ознак у моделі ризику")
plt.tight_layout()
plt.show()"""),

    md("""## 5. Приклад передбачення та рекомендації

Компонент повертає не лише клас, а й `confidence`, що керує переходом до
людини: `confidence < 0,55` → черга рев'ю ментора.
"""),

    code("""sample = pd.DataFrame([{
    "prior_gpa": 73, "avg_quiz_score": 68, "assignment_avg": 71,
    "submission_rate": 0.78, "avg_days_before_deadline": 0.5,
    "video_completion": 0.55, "forum_posts": 2, "logins_per_week": 3.4,
    "time_on_task_min": 29, "attempts_avg": 2.6, "late_submissions": 3,
    "self_efficacy": 2.9,
}])

proba = model.predict_proba(sample)[0]
idx = int(np.argmax(proba))
pred, conf = model.classes_[idx], float(proba[idx])

print("Клас:", pred)
print("Впевненість:", round(conf, 3))
print("Ймовірності:", {c: round(float(p), 3) for c, p in zip(model.classes_, proba)})
print("Рекомендація:", gc.recommend(pred, conf))"""),
]

nb = {
    "cells": cells,
    "metadata": {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3.12"},
    },
    "nbformat": 4,
    "nbformat_minor": 5,
}

OUT.write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")
print("saved", OUT)
