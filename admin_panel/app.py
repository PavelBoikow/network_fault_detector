import sys
import time
from pathlib import Path

import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


from app_core.database import (
    init_db,
    get_devices,
    get_open_incidents,
    get_latest_metrics,
)

from backend.monitoring_service import poll_all_devices

from admin_panel.ui.styles import (
    configure_page,
    apply_styles,
)

from admin_panel.ui.sidebar import render_sidebar

from admin_panel.ui.components import (
    render_header,
    render_status_cards,
    render_footer,
)

from admin_panel.ui.pages import (
    show_overview_tab,
    show_devices_tab,
    show_metrics_tab,
    show_incidents_tab,
    show_management_tab,
    show_export_tab,
    show_settings_tab,
    show_event_log_tab,
)


def main():
    init_db()

    poll_interval, auto_polling, selected_theme = render_sidebar()

    apply_styles(selected_theme)
    render_header()

    if auto_polling and not st.session_state.get("initial_poll_done", False):
        with st.spinner("Выполняется первичный опрос устройств..."):
            poll_all_devices()

        st.session_state["initial_poll_done"] = True
        st.rerun()

    devices = get_devices()
    incidents = get_open_incidents()
    latest_metrics = get_latest_metrics()

    render_status_cards(devices, incidents)

    st.divider()

    (
    tab_overview,
    tab_devices,
    tab_metrics,
    tab_incidents,
    tab_management,
    tab_export,
    tab_settings,
    tab_events,
) = st.tabs(
    [
        "Обзор",
        "Устройства",
        "Метрики и графики",
        "Инциденты",
        "Управление",
        "Экспорт",
        "Настройки",
        "Журнал событий",
    ]
)

    with tab_overview:
        show_overview_tab(devices, latest_metrics, selected_theme)

    with tab_devices:
        show_devices_tab(devices)

    with tab_metrics:
        show_metrics_tab(devices, latest_metrics, selected_theme)

    with tab_incidents:
        show_incidents_tab(incidents)

    with tab_management:
        show_management_tab(devices)

    with tab_export:
        show_export_tab(devices)

    with tab_settings:
        show_settings_tab()

    with tab_events:
        show_event_log_tab()

    render_footer()

    if auto_polling:
        st.info(f"Автоматический опрос включен. Интервал: {poll_interval} сек.")
        time.sleep(poll_interval)
        poll_all_devices()
        st.rerun()


configure_page()

if __name__ == "__main__":
    main()