import streamlit as st


PAGE_CONFIG = {
    "page_title": "Мониторинг локальной сети",
    "page_icon": "🖥️",
    "layout": "wide",
}


DARK_THEME_CSS = """
<style>
.stApp {
    background: #020617;
    color: #e5e7eb;
}

.block-container {
    max-width: 1250px;
    padding-top: 2rem;
    padding-bottom: 2rem;
}

/* Заголовок */
.main-title {
    font-size: 34px;
    line-height: 1.25;
    font-weight: 700;
    margin-bottom: 8px;
    color: #f8fafc;
}

.subtitle {
    color: #94a3b8;
    font-size: 16px;
    margin-bottom: 28px;
}

/* Карточки */
.status-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(145px, 1fr));
    gap: 16px;
    margin-bottom: 10px;
    align-items: stretch;
}

.status-card {
    height: 120px;
    box-sizing: border-box;
    padding: 16px 14px;
    border-radius: 16px;
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    box-shadow: 0 6px 18px rgba(15, 23, 42, 0.10);

    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    overflow: hidden;
    text-align: center;
}

.status-card-title {
    height: 42px;
    font-size: 14px;
    line-height: 1.3;
    color: #475569;
    margin-bottom: 8px;

    display: flex;
    align-items: center;
    justify-content: center;
}

.status-card-value {
    height: 34px;
    font-size: 30px;
    line-height: 34px;
    font-weight: 800;
    color: #0f172a;
}

/* Боковая панель */
[data-testid="stSidebar"] {
    background: #0f172a;
}

[data-testid="stSidebar"] label,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span {
    color: #e5e7eb;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #f8fafc;
}

/* Вкладки */
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    border-bottom: 1px solid #1e293b;
}

.stTabs [data-baseweb="tab"] {
    padding: 10px 16px;
    border-radius: 12px 12px 0 0;
    background: #0f172a;
    color: #cbd5e1;
}

.stTabs [aria-selected="true"] {
    background: #2563eb;
    color: #ffffff;
    border-bottom: 2px solid #ef4444;
}

/* Поля ввода */
[data-baseweb="input"] {
    background-color: #0f172a !important;
    border-color: #334155 !important;
}

[data-baseweb="input"] input {
    color: #f8fafc !important;
    background-color: #0f172a !important;
}

[data-baseweb="select"] > div {
    background-color: #0f172a !important;
    border-color: #334155 !important;
    color: #f8fafc !important;
}

[data-baseweb="select"] span {
    color: #f8fafc !important;
}

[data-baseweb="popover"] {
    background-color: #0f172a !important;
}

[role="listbox"] {
    background-color: #0f172a !important;
    color: #f8fafc !important;
}

[role="option"] {
    background-color: #0f172a !important;
    color: #f8fafc !important;
}

[role="option"]:hover {
    background-color: #1e293b !important;
}

/* Кнопки */
.stButton > button {
    background: #111827 !important;
    color: #f8fafc !important;
    border-radius: 10px;
    border: 1px solid #334155 !important;
    font-weight: 600;
}

.stButton > button:hover {
    background: #1e293b !important;
    border-color: #2563eb !important;
    color: #ffffff !important;
}

.stButton > button:disabled {
    background: #111827 !important;
    color: #94a3b8 !important;
    border-color: #334155 !important;
    opacity: 1 !important;
}

[data-testid="stSidebar"] button {
    background: #111827 !important;
    color: #f8fafc !important;
    border: 1px solid #334155 !important;
}

[data-testid="stSidebar"] button:hover {
    background: #1e293b !important;
    border-color: #2563eb !important;
    color: #ffffff !important;
}

[data-testid="stSidebar"] button:disabled {
    background: #111827 !important;
    color: #94a3b8 !important;
    border-color: #334155 !important;
    opacity: 1 !important;
}
/* Таблицы */
div[data-testid="stDataFrame"] {
    border-radius: 14px;
    overflow: hidden;
    border: 1px solid #1e293b;
}

[data-testid="stDataFrame"] {
    background-color: #0f172a !important;
}

[data-testid="stTable"] {
    background-color: #0f172a !important;
    color: #e5e7eb !important;
}
/* Кастомные таблицы */
.table-wrapper {
    width: 100%;
    max-height: 440px;
    overflow: auto;
    border-radius: 14px;
    border: 1px solid #1e293b;
    background: #020617;
}

.custom-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 14px;
    color: #f8fafc;
}

.custom-table th {
    position: sticky;
    top: 0;
    background: #111827;
    color: #cbd5e1;
    padding: 12px;
    text-align: left;
    border-bottom: 1px solid #334155;
}

.custom-table td {
    padding: 11px 12px;
    border-bottom: 1px solid #1e293b;
    color: #f8fafc;
}

.custom-table tr:nth-child(even) {
    background: #020617;
}

.custom-table tr:nth-child(odd) {
    background: #030712;
}

.custom-table tr:hover {
    background: #111827;
}
</style>
"""


LIGHT_THEME_CSS = """
<style>
.stApp {
    background: #f8fafc;
    color: #0f172a;
}

.block-container {
    max-width: 1250px;
    padding-top: 2rem;
    padding-bottom: 2rem;
}

/* Заголовок */
.main-title {
    font-size: 34px;
    line-height: 1.25;
    font-weight: 700;
    margin-bottom: 8px;
    color: #0f172a;
}

.subtitle {
    color: #64748b;
    font-size: 16px;
    margin-bottom: 28px;
}

/* Карточки */
.status-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(145px, 1fr));
    gap: 16px;
    margin-bottom: 10px;
    align-items: stretch;
}

.status-card {
    height: 120px;
    box-sizing: border-box;
    padding: 16px 14px;
    border-radius: 16px;
    background: #ffffff;
    border: 1px solid #e2e8f0;
    box-shadow: 0 6px 18px rgba(15, 23, 42, 0.08);

    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    overflow: hidden;
    text-align: center;
}

.status-card-title {
    height: 42px;
    font-size: 14px;
    line-height: 1.3;
    color: #475569;
    margin-bottom: 8px;

    display: flex;
    align-items: center;
    justify-content: center;
}

.status-card-value {
    height: 34px;
    font-size: 30px;
    line-height: 34px;
    font-weight: 800;
    color: #0f172a;
}

/* Боковая панель */
[data-testid="stSidebar"] {
    background: #ffffff;
    border-right: 1px solid #e2e8f0;
}

[data-testid="stSidebar"] label,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span {
    color: #0f172a;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #0f172a;
}

/* Вкладки */
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    border-bottom: 1px solid #cbd5e1;
}

.stTabs [data-baseweb="tab"] {
    padding: 10px 16px;
    border-radius: 12px 12px 0 0;
    background: #e2e8f0;
    color: #0f172a;
}

.stTabs [aria-selected="true"] {
    background: #2563eb;
    color: #ffffff;
    border-bottom: 2px solid #ef4444;
}

/* Поля ввода */
[data-baseweb="input"] {
    background-color: #ffffff !important;
    border-color: #cbd5e1 !important;
}

[data-baseweb="input"] input {
    color: #0f172a !important;
    background-color: #ffffff !important;
}

[data-baseweb="select"] > div {
    background-color: #ffffff !important;
    border-color: #cbd5e1 !important;
    color: #0f172a !important;
}

[data-baseweb="select"] span {
    color: #0f172a !important;
}

[data-baseweb="popover"] {
    background-color: #ffffff !important;
}

[role="listbox"] {
    background-color: #ffffff !important;
    color: #0f172a !important;
}

[role="option"] {
    background-color: #ffffff !important;
    color: #0f172a !important;
}

[role="option"]:hover {
    background-color: #e2e8f0 !important;
}

/* Кнопки */
.stButton > button {
    background: #ffffff !important;
    color: #0f172a !important;
    border-radius: 10px;
    border: 1px solid #cbd5e1 !important;
    font-weight: 600;
}

.stButton > button:hover {
    border-color: #2563eb !important;
    color: #2563eb !important;
}

.stButton > button:disabled {
    background: #e5e7eb !important;
    color: #64748b !important;
    border-color: #cbd5e1 !important;
    opacity: 1 !important;
}

/* Кнопки внутри боковой панели */
[data-testid="stSidebar"] button {
    background: #ffffff !important;
    color: #0f172a !important;
    border: 1px solid #cbd5e1 !important;
}

[data-testid="stSidebar"] button:hover {
    border-color: #2563eb !important;
    color: #2563eb !important;
}

[data-testid="stSidebar"] button:disabled {
    background: #e5e7eb !important;
    color: #64748b !important;
    border-color: #cbd5e1 !important;
    opacity: 1 !important;
}

button[data-testid="baseButton-secondary"] {
    background-color: #ffffff !important;
    color: #0f172a !important;
    border-color: #cbd5e1 !important;
}

/* Таблицы */
div[data-testid="stDataFrame"] {
    border-radius: 14px;
    overflow: hidden;
    border: 1px solid #e2e8f0;
}

[data-testid="stDataFrame"] {
    background-color: #ffffff !important;
}

[data-testid="stTable"] {
    background-color: #ffffff !important;
    color: #0f172a !important;
}
/* Кастомные таблицы */
.table-wrapper {
    width: 100%;
    max-height: 440px;
    overflow: auto;
    border-radius: 14px;
    border: 1px solid #cbd5e1;
    background: #ffffff;
}

.custom-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 14px;
    color: #0f172a;
}

.custom-table th {
    position: sticky;
    top: 0;
    background: #e2e8f0;
    color: #0f172a;
    padding: 12px;
    text-align: left;
    border-bottom: 1px solid #cbd5e1;
}

.custom-table td {
    padding: 11px 12px;
    border-bottom: 1px solid #e2e8f0;
    color: #0f172a;
}

.custom-table tr:nth-child(even) {
    background: #f8fafc;
}

.custom-table tr:nth-child(odd) {
    background: #ffffff;
}

.custom-table tr:hover {
    background: #e2e8f0;
}
/* Предупреждения в светлой теме */
[data-testid="stAlert"] {
    color: #0f172a !important;
}

[data-testid="stAlert"] * {
    color: #0f172a !important;
}

[data-testid="stAlert"][kind="warning"],
[data-testid="stAlert"] div {
    color: #0f172a !important;
}

/* Чекбоксы в светлой теме */
[data-testid="stCheckbox"] label,
[data-testid="stCheckbox"] span,
[data-testid="stCheckbox"] p {
    color: #0f172a !important;
}

[data-testid="stCheckbox"] div[data-testid="stMarkdownContainer"] p {
    color: #0f172a !important;
}

/* Сам квадрат чекбокса */
[data-testid="stCheckbox"] [data-baseweb="checkbox"] > div {
    background-color: #ffffff !important;
    border-color: #64748b !important;
}

/* Информационные блоки */
[data-testid="stNotification"] {
    color: #0f172a !important;
}
</style>
"""


def configure_page():
    st.set_page_config(**PAGE_CONFIG)


def apply_styles(theme: str = "dark"):
    if theme == "light":
        st.markdown(LIGHT_THEME_CSS, unsafe_allow_html=True)
    else:
        st.markdown(DARK_THEME_CSS, unsafe_allow_html=True)