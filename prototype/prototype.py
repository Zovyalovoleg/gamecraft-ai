"""
GameCraft AI — прототип компонента штучного інтелекту.

Задача: за цифровими слідами навчальної активності студента визначити
рівень ризику неуспішності за модулем (low / medium / high) і на основі
цього сформувати рекомендацію щодо складності наступного завдання.

Дані: самостійно сформований синтетичний набір (800 записів), що імітує
вивантаження з LMS GameCraft AI. Набір не містить персональних даних.

Запуск:
    python prototype.py
Результати:
    data/students.csv
    results/metrics.json
    results/test_cases.csv
    results/feature_importance.csv
    results/sample_prediction.json
    figures/confusion_matrix.png
    figures/feature_importance.png
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
)
from sklearn.model_selection import train_test_split

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = Path(__file__).resolve().parent
DATA_DIR = BASE / "data"
RES_DIR = BASE / "results"
FIG_DIR = BASE / "figures"
for d in (DATA_DIR, RES_DIR, FIG_DIR):
    d.mkdir(parents=True, exist_ok=True)

RANDOM_STATE = 42
FEATURES = [
    "prior_gpa",
    "avg_quiz_score",
    "assignment_avg",
    "submission_rate",
    "avg_days_before_deadline",
    "video_completion",
    "forum_posts",
    "logins_per_week",
    "time_on_task_min",
    "attempts_avg",
    "late_submissions",
    "self_efficacy",
]
TARGET = "risk_level"
CLASSES = ["low", "medium", "high"]


def _clip(value, low, high):
    return float(np.clip(value, low, high))


def generate_dataset(n: int = 800, seed: int = RANDOM_STATE) -> pd.DataFrame:
    """Формує синтетичний, але внутрішньо узгоджений набір даних.

    Спочатку генерується латентна «академічна стійкість» student_ability,
    а всі ознаки будуються навколо неї. Ризик визначається зваженою
    комбінацією ознак плюс шум — тому класи частково перетинаються,
    як у реальних даних.
    """
    rng = np.random.default_rng(seed)
    rows = []
    for _ in range(n):
        ability = rng.normal(0.0, 1.0)
        prior_gpa = _clip(78 + 8.5 * ability + rng.normal(0, 4.5), 48, 100)
        avg_quiz_score = _clip(74 + 12 * ability + rng.normal(0, 8), 30, 100)
        assignment_avg = _clip(76 + 11 * ability + rng.normal(0, 7), 35, 100)
        submission_rate = _clip(0.86 + 0.10 * ability + rng.normal(0, 0.08), 0.25, 1.0)
        avg_days_before_deadline = _clip(
            2.2 + 1.8 * ability + rng.normal(0, 1.7), -6, 10
        )
        video_completion = _clip(0.72 + 0.18 * ability + rng.normal(0, 0.12), 0.05, 1.0)
        forum_posts = int(_clip(7 + 5 * ability + rng.normal(0, 5), 0, 45))
        logins_per_week = _clip(4.6 + 1.5 * ability + rng.normal(0, 1.1), 0.5, 14)
        time_on_task_min = _clip(42 + 14 * ability + rng.normal(0, 12), 8, 120)
        attempts_avg = _clip(1.7 - 0.35 * ability + rng.normal(0, 0.45), 1.0, 4.5)
        late_submissions = int(_clip(1.4 - 1.0 * ability + rng.normal(0, 1.3), 0, 9))
        self_efficacy = _clip(3.6 + 0.7 * ability + rng.normal(0, 0.40), 1, 5)

        # Латентний індекс ризику: більше — краще.
        readiness = (
            0.26 * (prior_gpa - 75) / 10
            + 0.22 * (avg_quiz_score - 75) / 12
            + 0.20 * (assignment_avg - 75) / 12
            + 0.16 * (submission_rate - 0.8) / 0.15
            + 0.10 * (video_completion - 0.7) / 0.2
            + 0.06 * (self_efficacy - 3.5)
            + rng.normal(0, 0.40)
        )
        if readiness < -0.55:
            risk = "high"
        elif readiness < 0.55:
            risk = "medium"
        else:
            risk = "low"

        rows.append(
            {
                "student_id": f"S{len(rows) + 1:04d}",
                "prior_gpa": round(prior_gpa, 1),
                "avg_quiz_score": round(avg_quiz_score, 1),
                "assignment_avg": round(assignment_avg, 1),
                "submission_rate": round(submission_rate, 3),
                "avg_days_before_deadline": round(avg_days_before_deadline, 1),
                "video_completion": round(video_completion, 3),
                "forum_posts": forum_posts,
                "logins_per_week": round(logins_per_week, 1),
                "time_on_task_min": round(time_on_task_min, 1),
                "attempts_avg": round(attempts_avg, 2),
                "late_submissions": late_submissions,
                "self_efficacy": round(self_efficacy, 1),
                TARGET: risk,
            }
        )
    return pd.DataFrame(rows)


def train_model(df: pd.DataFrame):
    X = df[FEATURES]
    y = df[TARGET]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=RANDOM_STATE, stratify=y
    )
    model = RandomForestClassifier(
        n_estimators=350,
        max_depth=8,
        min_samples_leaf=4,
        class_weight="balanced",
        random_state=RANDOM_STATE,
        n_jobs=-1,
    )
    model.fit(X_train, y_train)
    return model, X_train, X_test, y_train, y_test


def evaluate(model, X_test, y_test) -> dict:
    y_pred = model.predict(X_test)
    report = classification_report(
        y_test, y_pred, labels=CLASSES, output_dict=True, zero_division=0
    )
    cm = confusion_matrix(y_test, y_pred, labels=CLASSES).tolist()
    metrics = {
        "n_train": int(len(y_test) * 3),
        "n_test": int(len(y_test)),
        "accuracy": round(float(accuracy_score(y_test, y_pred)), 4),
        "macro_f1": round(float(f1_score(y_test, y_pred, average="macro")), 4),
        "classification_report": report,
        "confusion_matrix": cm,
        "labels": CLASSES,
    }
    return metrics, y_pred


def plot_confusion(cm: list[list[int]], path: Path) -> None:
    fig, ax = plt.subplots(figsize=(5.4, 4.6))
    data = np.array(cm)
    im = ax.imshow(data, cmap="Blues")
    ax.set_xticks(range(len(CLASSES)), CLASSES)
    ax.set_yticks(range(len(CLASSES)), CLASSES)
    ax.set_xlabel("Передбачений клас")
    ax.set_ylabel("Фактичний клас")
    ax.set_title("Матриця помилок (тестова вибірка)")
    for i in range(data.shape[0]):
        for j in range(data.shape[1]):
            ax.text(
                j, i, str(data[i, j]), ha="center", va="center",
                color="white" if data[i, j] > data.max() / 2 else "black",
                fontsize=12,
            )
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    fig.tight_layout()
    fig.savefig(path, dpi=180)
    plt.close(fig)


def plot_importances(model, path: Path) -> pd.DataFrame:
    imp = pd.DataFrame(
        {"feature": FEATURES, "importance": model.feature_importances_}
    ).sort_values("importance", ascending=True)
    fig, ax = plt.subplots(figsize=(7.2, 5.2))
    ax.barh(imp["feature"], imp["importance"], color="#3b6ea5")
    ax.set_xlabel("Внесок ознаки")
    ax.set_title("Важливість ознак у моделі ризику")
    fig.tight_layout()
    fig.savefig(path, dpi=180)
    plt.close(fig)
    return imp.sort_values("importance", ascending=False)


# Порогові правила використання результату (DP-04, ПР-7):
#   confidence >= 0.80        -> рішення застосовується автоматично;
#   0.55 <= confidence < 0.80 -> пропозиція йде в чергу рев'ю ментора;
#   confidence < 0.55         -> результат не використовується, рівень не змінюється.
# Асиметричне правило: зниження складності для high дозволене автоматично
# вже з confidence >= 0.70 (пропуск студента з високим ризиком дорожчий).
AUTO_THRESHOLD = 0.80
REVIEW_THRESHOLD = 0.55
HIGH_AUTO_THRESHOLD = 0.70

BASE_ACTIONS = {
    "high": ("simplify_and_escalate", -1,
             "Знизити складність на один рівень і призначити зустріч з ментором."),
    "medium": ("keep_with_hint", 0,
               "Залишити поточний рівень, додати підказку та проміжний чекпоінт."),
    "low": ("increase_difficulty", 1,
            "Підвищити складність на один рівень і запропонувати бонусне завдання."),
}


def recommend(risk: str, confidence: float) -> dict:
    """Гібридне правило: модель визначає ризик, правила — дію та режим контролю."""
    if confidence < REVIEW_THRESHOLD:
        return {
            "action": "reject_low_confidence",
            "mode": "rejected",
            "proposed_action": None,
            "difficulty_delta": 0,
            "message": "Низька впевненість моделі — результат не використовується, "
                       "рівень не змінюється, випадок позначено для ментора.",
        }
    action, delta, message = BASE_ACTIONS[risk]
    auto = confidence >= AUTO_THRESHOLD or (
        risk == "high" and confidence >= HIGH_AUTO_THRESHOLD
    )
    if auto:
        return {
            "action": action,
            "mode": "auto",
            "proposed_action": action,
            "difficulty_delta": delta,
            "message": message,
        }
    return {
        "action": "mentor_review",
        "mode": "review",
        "proposed_action": action,
        "difficulty_delta": 0,
        "message": f"Пропозиція «{action}» передана ментору на підтвердження; "
                   "до рішення завдання видається на поточному рівні.",
    }


def format_action(rec: dict) -> str:
    """Короткий запис дії для таблиць звітів."""
    if rec["mode"] == "review":
        return f"mentor_review ({rec['proposed_action']})"
    return rec["action"]


def evaluate_test_cases(model) -> pd.DataFrame:
    """17 контрольних прикладів: 6 типових, 6 межових, 5 суперечливих."""
    cases = [
        # (prior_gpa, quiz, assignment, submission, days, video, forum, logins, time, attempts, late, self_eff, expected)
        (91, 95, 93, 1.0, 5.0, 0.95, 18, 7.2, 65, 1.1, 0, 4.8, "low"),
        (86, 88, 90, 0.95, 4.0, 0.9, 12, 6.5, 55, 1.2, 0, 4.4, "low"),
        (79, 80, 82, 0.85, 2.0, 0.75, 8, 5.0, 45, 1.6, 1, 3.8, "medium"),
        (74, 72, 70, 0.8, 1.0, 0.65, 5, 4.0, 38, 2.0, 2, 3.4, "medium"),
        (62, 55, 58, 0.55, -1.0, 0.4, 1, 2.5, 22, 3.0, 4, 2.4, "high"),
        (55, 48, 52, 0.45, -2.5, 0.30, 0, 2.0, 18, 3.4, 5, 2.0, "high"),
        # межові випадки
        (78, 79, 77, 0.88, 2.5, 0.78, 7, 5.1, 44, 1.5, 1, 3.9, "medium"),
        (80, 84, 81, 0.9, 3.0, 0.8, 9, 5.4, 47, 1.4, 1, 4.0, "medium"),
        (70, 74, 72, 0.82, 1.5, 0.7, 4, 4.2, 35, 2.2, 2, 3.2, "medium"),
        (84, 76, 79, 0.7, 0.5, 0.55, 2, 3.5, 30, 2.5, 3, 3.0, "high"),
        (90, 90, 88, 0.92, 3.5, 0.88, 10, 6.0, 52, 1.4, 0, 4.3, "low"),
        (60, 65, 63, 0.7, 0.0, 0.5, 3, 3.0, 28, 2.8, 3, 2.8, "high"),
        # проблемні / суперечливі профілі (для аналізу помилок)
        (89, 58, 86, 0.97, 4.2, 0.92, 14, 6.2, 52, 1.2, 0, 4.6, "low"),
        (57, 86, 61, 0.92, 3.6, 0.88, 10, 6.0, 58, 1.1, 0, 4.5, "medium"),
        (76, 69, 90, 0.62, -1.2, 0.48, 3, 3.4, 31, 2.5, 3, 3.1, "medium"),
        (83, 67, 66, 0.86, 1.8, 0.66, 5, 4.6, 37, 1.9, 1, 3.5, "medium"),
        (64, 61, 76, 0.55, 0.2, 0.42, 1, 2.9, 24, 2.7, 4, 2.6, "high"),
    ]
    rows = []
    for n, c in enumerate(cases, 1):
        feats = dict(zip(FEATURES, c[:-1]))
        X = pd.DataFrame([feats])
        proba = model.predict_proba(X)[0]
        classes = list(model.classes_)
        idx = int(np.argmax(proba))
        pred = classes[idx]
        conf = float(proba[idx])
        rec = recommend(pred, conf)
        rows.append(
            {
                "case": n,
                **feats,
                "expected": c[-1],
                "predicted": pred,
                "confidence": round(conf, 3),
                "correct": "так" if pred == c[-1] else "ні",
                "recommended_action": format_action(rec),
                "mode": rec["mode"],
            }
        )
    return pd.DataFrame(rows)


def main() -> None:
    df = generate_dataset()
    df.to_csv(DATA_DIR / "students.csv", index=False, encoding="utf-8")

    model, X_train, X_test, y_train, y_test = train_model(df)
    metrics, _ = evaluate(model, X_test, y_test)
    metrics["n_train"] = int(len(X_train))
    metrics["n_test"] = int(len(X_test))

    with open(RES_DIR / "metrics.json", "w", encoding="utf-8") as f:
        json.dump(metrics, f, ensure_ascii=False, indent=2)

    plot_confusion(metrics["confusion_matrix"], FIG_DIR / "confusion_matrix.png")
    imp = plot_importances(model, FIG_DIR / "feature_importance.png")
    imp.to_csv(RES_DIR / "feature_importance.csv", index=False, encoding="utf-8")

    test_cases = evaluate_test_cases(model)
    test_cases.to_csv(RES_DIR / "test_cases.csv", index=False, encoding="utf-8")

    sample = pd.DataFrame(
        [
            {
                "prior_gpa": 73,
                "avg_quiz_score": 68,
                "assignment_avg": 71,
                "submission_rate": 0.78,
                "avg_days_before_deadline": 0.5,
                "video_completion": 0.55,
                "forum_posts": 2,
                "logins_per_week": 3.4,
                "time_on_task_min": 29,
                "attempts_avg": 2.6,
                "late_submissions": 3,
                "self_efficacy": 2.9,
            }
        ]
    )
    proba = model.predict_proba(sample)[0]
    idx = int(np.argmax(proba))
    pred = model.classes_[idx]
    conf = float(proba[idx])
    with open(RES_DIR / "sample_prediction.json", "w", encoding="utf-8") as f:
        json.dump(
            {
                "input": sample.iloc[0].to_dict(),
                "risk_level": pred,
                "confidence": round(conf, 3),
                "probabilities": {
                    c: round(float(p), 3) for c, p in zip(model.classes_, proba)
                },
                "recommendation": recommend(pred, conf),
            },
            f,
            ensure_ascii=False,
            indent=2,
        )

    print("Accuracy:", metrics["accuracy"])
    print("Macro F1:", metrics["macro_f1"])
    print(test_cases[["case", "expected", "predicted", "confidence", "correct"]].to_string(index=False))


if __name__ == "__main__":
    main()
