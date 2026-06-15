import streamlit as st
from config.settings import DEVICE_TYPES

from app_core.database import get_devices, add_device
from backend.monitoring_service import poll_all_devices
from admin_panel.ui.validators import is_valid_ip


def render_sidebar():
    st.sidebar.header("Добавление устройства")

    ip_address = st.sidebar.text_input("IP-адрес")
    device_name = st.sidebar.text_input("Имя устройства")
    device_type = st.sidebar.selectbox(
        "Тип устройства",
        DEVICE_TYPES,
        index=0
    )

    if st.sidebar.button("Добавить устройство"):
        ip_address = ip_address.strip()
        device_name = device_name.strip()
        device_type = device_type.strip()

        if not ip_address or not device_name or not device_type:
            st.sidebar.warning("Заполните все поля.")
        elif not is_valid_ip(ip_address):
            st.sidebar.warning("Введите корректный IP-адрес.")
        else:
            success, message = add_device(ip_address, device_name, device_type)

            if success:
                st.sidebar.success(message)
                st.rerun()
            else:
                st.sidebar.warning(message)

    st.sidebar.divider()
    st.sidebar.header("Мониторинг")

    poll_interval = st.sidebar.number_input(
        "Интервал автоопроса, секунд",
        min_value=5,
        max_value=300,
        value=30,
        step=5
    )

    auto_polling = st.sidebar.checkbox(
        "Автоматический опрос устройств",
        value=True
    )

    if st.sidebar.button("Проверить устройства сейчас"):
        if not get_devices():
            st.sidebar.warning("Список устройств пуст.")
        else:
            with st.spinner("Выполняется опрос устройств..."):
                poll_all_devices()

            st.sidebar.success("Опрос устройств завершен.")
            st.rerun()

    st.sidebar.divider()
    st.sidebar.header("Настройки интерфейса")

    selected_theme_label = st.sidebar.selectbox(
        "Тема оформления",
        ["Тёмная", "Светлая"],
        index=0
    )

    selected_theme = "light" if selected_theme_label == "Светлая" else "dark"

    return poll_interval, auto_polling, selected_theme