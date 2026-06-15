import streamlit as st


def render_header():
    st.markdown(
        '<div class="main-title">Система определения неисправностей в локальной сети</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">Административная панель мониторинга устройств, метрик и инцидентов</div>',
        unsafe_allow_html=True
    )


def render_status_cards(devices, incidents):
    total_devices = len(devices)
    available_count = len([device for device in devices if device[4] == "Доступно"])
    unavailable_count = len([device for device in devices if device[4] == "Недоступно"])
    unchecked_count = len([device for device in devices if device[4] == "Не проверено"])
    open_incidents_count = len(incidents)

    cards = [
        ("Всего устройств", total_devices),
        ("Доступно", available_count),
        ("Недоступно", unavailable_count),
        ("Не проверено", unchecked_count),
        ("Открытые инциденты", open_incidents_count),
    ]

    columns = st.columns(len(cards))

    for column, card in zip(columns, cards):
        title, value = card

        with column:
            st.markdown(
                f"""
                <div class="status-card">
                    <div class="status-card-title">{title}</div>
                    <div class="status-card-value">{value}</div>
                </div>
                """,
                unsafe_allow_html=True
            )


def render_footer():
    st.caption(
        "Система выполняет опрос устройств, сохраняет метрики и фиксирует отклонения от нормального состояния."
    )

def render_dataframe(df):
    html_table = df.to_html(
        index=False,
        escape=True,
        classes="custom-table"
    )

    st.markdown(
        f"""
        <div class="table-wrapper">
            {html_table}
        </div>
        """,
        unsafe_allow_html=True
    )