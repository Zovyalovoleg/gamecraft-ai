"""Генерація схем до практичних робіт проєкту GameCraft AI."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Polygon

matplotlib.rcParams["font.family"] = "DejaVu Sans"
matplotlib.rcParams["axes.unicode_minus"] = False

OUT = Path(r"C:\Users\broyl\Documents\gamecraft-ai\docs\figures")
OUT.mkdir(parents=True, exist_ok=True)

C_BLUE, C_BLUE_E = "#dbe8f7", "#4a7eb5"
C_GREEN, C_GREEN_E = "#dff0e2", "#4a8f5f"
C_YELLOW, C_YELLOW_E = "#fdf1d6", "#b8892e"
C_GRAY, C_GRAY_E = "#eceff3", "#7b8794"
C_RED, C_RED_E = "#fbe3e0", "#bf6a5f"
C_PURPLE, C_PURPLE_E = "#e8e1f5", "#7a5fa8"
C_ORANGE, C_ORANGE_E = "#f6e3d2", "#b5762f"


def canvas(w=13.0, h=7.4):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    fig.patch.set_facecolor("white")
    return fig, ax


def box(ax, x, y, w, h, text, fc=C_BLUE, ec=C_BLUE_E, fs=9.5, bold=False, lw=1.3):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                                boxstyle="round,pad=0.3,rounding_size=1.0",
                                linewidth=lw, facecolor=fc, edgecolor=ec, zorder=2))
    ax.text(x, y, text, ha="center", va="center", fontsize=fs,
            fontweight="bold" if bold else "normal", zorder=3, linespacing=1.4)


def diamond(ax, x, y, w, h, text, fc=C_YELLOW, ec=C_YELLOW_E, fs=7.6):
    pts = [(x, y + h / 2), (x + w / 2, y), (x, y - h / 2), (x - w / 2, y)]
    ax.add_patch(Polygon(pts, closed=True, facecolor=fc, edgecolor=ec, lw=1.3, zorder=2))
    ax.text(x, y, text, ha="center", va="center", fontsize=fs, zorder=3, linespacing=1.25)


def arrow(ax, p1, p2, label="", fs=7.5, color="#3c4a57", style="-|>",
          rad=0.0, lw=1.25, lx=0, ly=0, ls="-", ha="center"):
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle=style, mutation_scale=13,
                                 linewidth=lw, color=color, zorder=1,
                                 connectionstyle=f"arc3,rad={rad}", linestyle=ls,
                                 shrinkA=2, shrinkB=2))
    if label:
        mx, my = (p1[0] + p2[0]) / 2 + lx, (p1[1] + p2[1]) / 2 + ly
        ax.text(mx, my, label, ha=ha, va="center", fontsize=fs, color="#233240",
                zorder=4, linespacing=1.35,
                bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.95))


def title(ax, text, sub=""):
    ax.text(50, 97, text, ha="center", va="center", fontsize=13.5, fontweight="bold",
            color="#1d2b3a")
    if sub:
        ax.text(50, 92.6, sub, ha="center", va="center", fontsize=9, color="#5b6b7b")


# ───────────────── 1. Контекстна діаграма ─────────────────
def fig_context():
    fig, ax = canvas(13.2, 8.0)
    title(ax, "Рисунок 1 — Контекстна діаграма системи GameCraft AI",
          "зовнішні сутності та основні інформаційні потоки")

    box(ax, 50, 50, 30, 16,
        "GameCraft AI\nадаптивна освітня платформа\n(ядро системи + AI-модуль)",
        fc="#cfe0f5", ec="#2f5f96", fs=10.5, bold=True, lw=1.9)

    box(ax, 11, 80, 18, 8, "Студент\n(game-design)", fc=C_GREEN, ec=C_GREEN_E)
    box(ax, 50, 86, 21, 7, "Ментор / викладач", fc=C_GREEN, ec=C_GREEN_E)
    box(ax, 89, 80, 18, 8, "Методист\n(автор контенту)", fc=C_GREEN, ec=C_GREEN_E)
    box(ax, 91, 50, 17, 8, "Google\nClassroom", fc=C_GRAY, ec=C_GRAY_E)
    box(ax, 89, 22, 17, 8, "GitHub\n(здача коду)", fc=C_GRAY, ec=C_GRAY_E)
    box(ax, 50, 14, 24, 8, "Хмарний LLM-сервіс\n(генерація підказок)", fc=C_GRAY, ec=C_GRAY_E)
    box(ax, 11, 22, 19, 8, "Система\nаналітики ВНЗ", fc=C_GRAY, ec=C_GRAY_E)

    arrow(ax, (19.5, 76.6), (36.2, 57.6), "профіль, дії,\nвідповіді", lx=-3, ly=5, style="<|-|>")
    arrow(ax, (50, 82.1), (50, 58.4), "рубрики, рішення,\nпідтвердження", lx=13, ly=0, style="<|-|>")
    arrow(ax, (80.4, 76.6), (63.8, 57.6), "навчальний контент,\nкритерії", lx=2, ly=5, style="<|-|>")
    arrow(ax, (82.1, 50), (65.3, 50), "оцінки та\nподії курсу", ly=6.2, style="<|-|>")
    arrow(ax, (80.6, 26.2), (60.6, 43.2), "метадані\nрепозиторію", lx=4, ly=-3.5, style="<|-|>")
    arrow(ax, (50, 41.4), (50, 18.4), "запит на підказку /\nтекст підказки", lx=13.5, style="<|-|>")
    arrow(ax, (20.4, 26.2), (38.2, 42.4), "агреговані\nпоказники", lx=-3, ly=-3.5, style="<|-|>")

    fig.savefig(OUT / "fig1_context.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


# ───────────────── 2. Дані → Система → Результат ─────────────────
def fig_data_flow():
    fig, ax = canvas(13.2, 7.0)
    title(ax, "Рисунок 2 — Схема «Дані → Система → Результат»",
          "рух даних від джерел до кінцевого результату для користувача")

    box(ax, 15, 84, 24, 6.5, "ДАНІ (вхід)", fc="#cfe0f5", ec="#2f5f96", bold=True, fs=10)
    box(ax, 50, 84, 26, 6.5, "СИСТЕМА (обробка)", fc="#cfe0f5", ec="#2f5f96", bold=True, fs=10)
    box(ax, 85, 84, 22, 6.5, "РЕЗУЛЬТАТ (вихід)", fc="#cfe0f5", ec="#2f5f96", bold=True, fs=10)

    rows = [
        ("Профіль студента,\nпопередні оцінки", "Нормалізація,\nпобудова ознак", "Рівень ризику\n(low / medium / high)"),
        ("Логи LMS: входи,\nперегляди, час", "ML-модель\n(класифікація)", "Пояснення рішення\n(топ-ознаки)"),
        ("Подання робіт,\nоцінки за рубрикою", "Правила адаптації\nскладності", "Рекомендоване\nнаступне завдання"),
        ("Анкети, GitHub,\nGoogle Classroom", "Генерація підказок\n(LLM + шаблон)", "Підказка / черга\nна рев'ю ментора"),
    ]
    y = 68
    for d, s, r in rows:
        box(ax, 15, y, 24, 11, d, fc=C_GREEN, ec=C_GREEN_E, fs=8.4)
        box(ax, 50, y, 26, 11, s, fc=C_YELLOW, ec=C_YELLOW_E, fs=8.4)
        box(ax, 85, y, 22, 11, r, fc=C_PURPLE, ec=C_PURPLE_E, fs=8.4)
        arrow(ax, (27.5, y), (36.5, y))
        arrow(ax, (63.5, y), (73.5, y))
        y -= 16

    box(ax, 50, 8, 62, 6, "Сховище: PostgreSQL · Feature Store · "
                          "Data Lake (події та роботи) · журнал рішень",
        fc=C_GRAY, ec=C_GRAY_E, fs=8.4)
    arrow(ax, (50, 15.6), (50, 12.4), style="<|-|>")
    fig.savefig(OUT / "fig2_data_flow.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


# ───────────────── 3. Use case → decision points ─────────────────
def fig_uc_dp():
    fig, ax = canvas(13.4, 7.6)
    title(ax, "Рисунок 3 — Сценарій UC-02 «Отримати адаптивне завдання» з точками рішень",
          "DP-02…DP-05 вбудовані у потік виконання сценарію")

    box(ax, 8, 62, 14, 11, "Студент\nвідкриває модуль", fc=C_GREEN, ec=C_GREEN_E, fs=8.4)
    box(ax, 25, 62, 15, 11, "Збір ознак\n(телеметрія + оцінки)", fc=C_BLUE, ec=C_BLUE_E, fs=8.4)
    arrow(ax, (15.2, 62), (17.3, 62))

    diamond(ax, 43.5, 62, 14, 14, "DP-02\nДостатньо\nданих?", fs=7.4)
    arrow(ax, (32.7, 62), (36.3, 62))

    diamond(ax, 62.5, 62, 15, 15, "DP-03\nОцінка ризику\nМЛ-моделлю", fs=7.4)
    arrow(ax, (50.7, 62), (54.8, 62))

    diamond(ax, 80.5, 62, 14, 14, "DP-04\nВпевненість\n≥ 0,8?", fs=7.4)
    arrow(ax, (70.2, 62), (73.3, 62), "так", fs=7.4, ly=2.6)
    arrow(ax, (87.7, 62), (89.3, 62))

    box(ax, 94, 62, 10, 9.5, "Видати\nзавдання", fc=C_GREEN, ec=C_GREEN_E, fs=7.8)

    box(ax, 43.5, 26, 15, 10, "Резервне\nправило (scoring)", fc=C_YELLOW, ec=C_YELLOW_E, fs=8)
    arrow(ax, (43.5, 54.4), (43.5, 31.4), "ні", fs=7.6, lx=3)

    box(ax, 62.5, 26, 16, 10, "DP-05\nСкоригувати\nскладність", fc=C_YELLOW, ec=C_YELLOW_E, fs=7.8)
    arrow(ax, (51.2, 26), (54.3, 26))
    arrow(ax, (70.7, 29.6), (79.4, 54.2), fs=6.8, rad=-0.1)
    ax.text(71.5, 42.5, "складність\nскориговано", ha="right", va="center",
            fontsize=6.8, color="#233240",
            bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="none"))

    box(ax, 91.5, 22, 14, 12, "Черга на\nрев'ю\nментора\n(HITL)", fc=C_RED, ec=C_RED_E, fs=7.8)
    arrow(ax, (86.4, 54.4), (92.5, 28.4), fs=6.8, rad=0.1)
    ax.text(93.2, 40, "ні /\nнизька\nвпевненість", ha="center", va="center",
            fontsize=6.8, color="#233240",
            bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="none"))

    box(ax, 20, 26, 24, 11,
        "Ментор бачить ризик, топ-ознаки\nта пропозицію ШІ і підтверджує\nабо змінює рішення",
        fc=C_RED, ec=C_RED_E, fs=7.4)
    arrow(ax, (91.5, 15.8), (24, 15.8), "", style="-|>", ls="--",
          color="#bf6a5f", rad=0.0, lw=1.0)
    arrow(ax, (24, 15.8), (20.6, 20.6), "", style="-|>", ls="--",
          color="#bf6a5f", rad=0.0, lw=1.0)
    ax.text(58, 9.5, "ескалація: якщо ментор не реагує протягом 24 год — нагадування",
            ha="center", fontsize=7.0, color="#a05a50")

    ax.text(50, 6, "Позначення: ромб — точка прийняття рішення (decision point); "
                   "прямокутник — дія або компонент системи.",
            ha="center", fontsize=8.0, color="#5b6b7b")
    fig.savefig(OUT / "fig3_uc_dp.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


# ───────────────── 4. Логічна архітектура ─────────────────
def fig_architecture():
    fig, ax = canvas(13.6, 9.0)
    title(ax, "Рисунок 4 — Логічна архітектура GameCraft AI",
          "клієнти → сервіси → дані → AI-компонент → рішення → результат")

    box(ax, 14, 85, 20, 6.2, "Студент", fc=C_GREEN, ec=C_GREEN_E, fs=9)
    box(ax, 49, 85, 22, 6.2, "Ментор / викладач", fc=C_GREEN, ec=C_GREEN_E, fs=9)
    box(ax, 82, 85, 24, 6.2, "Методист / адміністратор", fc=C_GREEN, ec=C_GREEN_E, fs=9)

    box(ax, 26, 76, 42, 7, "Клієнтський шар: веб-застосунок студента,\n"
                            "консоль ментора, редактор методиста",
        fc=C_BLUE, ec=C_BLUE_E, fs=8.6)
    arrow(ax, (14, 81.9), (20, 79.7))
    arrow(ax, (49, 81.9), (42, 79.7))
    arrow(ax, (82, 81.9), (48, 79.7))

    box(ax, 26, 66.5, 42, 5.6, "API Gateway / BFF (автентифікація, маршрутизація, ліміти)",
        fc=C_GRAY, ec=C_GRAY_E, fs=8.6)
    arrow(ax, (26, 72.5), (26, 69.4), style="<|-|>")

    svc_x = [8, 24.8, 41.6, 58.4, 75.2, 92]
    svc = ["Сервіс\nнавчального\nконтенту", "Сервіс\nподань і\nоцінювання",
           "Сервіс\nтелеметрії\nактивності", "Сервіс\nсповіщень",
           "Менторська\nконсоль\n(HITL-черга)", "Сервіс\nаудиту\nрішень"]
    ax.plot([8, 92], [60.2, 60.2], color="#9aa7b4", lw=1.0, zorder=0)
    arrow(ax, (26, 63.6), (26, 60.2), style="-", lw=1.0, color="#9aa7b4")
    for x, t in zip(svc_x, svc):
        box(ax, x, 49.5, 14, 10.5, t, fc=C_BLUE, ec=C_BLUE_E, fs=8)
        arrow(ax, (x, 60.2), (x, 55.1), lw=1.1)

    box(ax, 50, 32, 78, 12.5,
        "AI-КОМПОНЕНТ: Risk & Adaptation Engine\n"
        "Feature pipeline → ML-класифікатор ризику → Rule engine адаптації\n"
        "→ LLM-генератор підказок → Explainability (SHAP)",
        fc=C_ORANGE, ec=C_ORANGE_E, fs=9.0, lw=1.8)
    arrow(ax, (40, 44.1), (40, 38.6), lw=1.1)
    arrow(ax, (58, 38.6), (58, 44.1), lw=1.1)
    ax.text(33.5, 41.4, "ознаки,\nконтекст", ha="center", va="center", fontsize=7.2,
            bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="none"))
    ax.text(64.5, 41.4, "ризик,\nрекомендація", ha="center", va="center", fontsize=7.2,
            bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="none"))

    box(ax, 24, 14.5, 38, 8, "PostgreSQL — операційні дані\n(профілі, курси, оцінки)",
        fc=C_PURPLE, ec=C_PURPLE_E, fs=8)
    box(ax, 55, 14.5, 22, 8, "Feature Store\nта журнал рішень", fc=C_PURPLE, ec=C_PURPLE_E, fs=8)
    box(ax, 85, 14.5, 26, 8, "Data Lake (S3): події,\nроботи, артефакти", fc=C_PURPLE, ec=C_PURPLE_E, fs=8)
    arrow(ax, (24, 25.6), (24, 18.8), style="<|-|>", lw=1.1)
    arrow(ax, (55, 25.6), (55, 18.8), style="<|-|>", lw=1.1)
    arrow(ax, (85, 25.6), (85, 18.8), style="<|-|>", lw=1.1)

    box(ax, 24, 4.5, 38, 5.5, "Google Classroom API · GitHub API", fc="#f0f0f0", ec=C_GRAY_E, fs=8.4)
    box(ax, 76, 4.5, 40, 5.5, "Хмарний LLM API · сервіс аналітики ВНЗ", fc="#f0f0f0", ec=C_GRAY_E, fs=8.4)
    arrow(ax, (30, 10.4), (30, 7.4), style="<|-|>", lw=1.0)
    arrow(ax, (60, 10.4), (66, 7.4), style="<|-|>", lw=1.0)
    fig.savefig(OUT / "fig4_architecture.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


# ───────────────── 5. AI-компонент ─────────────────
def fig_ai_component():
    fig, ax = canvas(13.4, 6.6)
    title(ax, "Рисунок 5 — Схема роботи AI-компонента",
          "джерело даних → підготовка → модель → результат → decision point → дія")

    stages = [
        (10, "Джерела даних\nLMS, оцінки,\nGitHub, анкети", C_GREEN, C_GREEN_E),
        (30, "Підготовка ознак\nочищення,\nагрегація", C_BLUE, C_BLUE_E),
        (50, "ML-модель\nRandomForest\n(3 класи ризику)", C_ORANGE, C_ORANGE_E),
        (70, "Результат\nrisk + probability\n+ топ-ознаки", C_PURPLE, C_PURPLE_E),
        (90, "Decision point\nDP-03 / DP-04", C_YELLOW, C_YELLOW_E),
    ]
    for x, t, fc, ec in stages:
        box(ax, x, 74, 16, 13, t, fc=fc, ec=ec, fs=8.2)
    for x in (18.8, 38.8, 58.8, 78.8):
        arrow(ax, (x, 74), (x + 2.4, 74))

    box(ax, 45, 46, 66, 13,
        "Rule engine: confidence ≥ 0,8 → автоматичне рішення;\n"
        "0,5–0,79 → черга рев'ю ментора; < 0,5 → результат не використовується.\n"
        "LLM формує пояснення та підказку українською мовою на основі топ-ознак.",
        fc=C_GRAY, ec=C_GRAY_E, fs=8.0)
    arrow(ax, (70, 67.2), (70, 52.8), "рішення моделі", fs=7.2, lx=-8)

    box(ax, 90, 46, 15, 12, "Дія системи:\nадаптація або\nескалація", fc=C_GREEN, ec=C_GREEN_E, fs=8.0)
    arrow(ax, (78.3, 46), (82.2, 46))

    box(ax, 20, 20, 30, 10, "Журнал рішень\n(аудит, версія моделі,\nознаки, confidence)",
        fc=C_PURPLE, ec=C_PURPLE_E, fs=7.8)
    arrow(ax, (30, 39.3), (24, 25.3), "лог", fs=7.2, lx=-2, ly=1)

    box(ax, 68, 20, 48, 10, "Зворотний зв'язок: фактичний результат модуля\n"
                            "використовується для перенавчання моделі (щомісяця)",
        fc="#eef4ea", ec="#6f8f6f", fs=8.0)
    arrow(ax, (90, 39.8), (84, 25.3), "", ls="--", lw=1.0, color="#6f8f6f")
    fig.savefig(OUT / "fig5_ai_component.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


# ───────────────── 6. Місце прототипу в системі ─────────────────
def fig_integration():
    fig, ax = canvas(13.2, 5.4)
    title(ax, "Рисунок 6 — Місце прототипу в архітектурі системи",
          "компонент системи → вхідні дані → прототип → результат → наступний компонент / людина")

    box(ax, 11, 62, 17, 13, "Сервіс\nтелеметрії\nта оцінювання", fc=C_BLUE, ec=C_BLUE_E, fs=8.4)
    box(ax, 31, 62, 17, 13, "Вектор ознак\n(12 ознак,\nCSV/JSON)", fc=C_PURPLE, ec=C_PURPLE_E, fs=8.4)
    box(ax, 52, 62, 18, 13, "Прототип\nprototype.py\nRandomForest", fc=C_ORANGE, ec=C_ORANGE_E, fs=8.6, bold=True)
    box(ax, 73, 62, 17, 13, "Результат:\nrisk_level,\nconfidence", fc=C_PURPLE, ec=C_PURPLE_E, fs=8.4)
    box(ax, 92, 62, 13, 13, "Curriculum\nAdapter /\nментор", fc=C_GREEN, ec=C_GREEN_E, fs=8.0)

    for x in (19.8, 39.8, 61.3, 81.8):
        arrow(ax, (x, 62), (x + 1.6, 62))

    box(ax, 63, 28, 62, 10,
        "Якщо confidence < 0,55 — результат не адаптує контент автоматично,\n"
        "а потрапляє у чергу рев'ю ментора (human-in-the-loop)",
        fc=C_RED, ec=C_RED_E, fs=8.2)
    arrow(ax, (73, 55.2), (66, 33.3), "", rad=-0.1, lw=1.1, color="#bf6a5f")

    ax.text(50, 8, "Прототип реалізує лише функцію оцінювання ризику; "
                   "адаптація контенту виконується правилами сервісу Curriculum Adapter.",
            ha="center", fontsize=8.0, color="#5b6b7b")
    fig.savefig(OUT / "fig6_integration.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    fig_context()
    fig_data_flow()
    fig_uc_dp()
    fig_architecture()
    fig_ai_component()
    fig_integration()
    print("ok")
