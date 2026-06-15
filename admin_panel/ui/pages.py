import pandas as pd
import streamlit as st
from datetime import datetime
from config.settings import DEVICE_TYPES
from admin_panel.ui.components import render_dataframe

from app_core.database import (
    update_device,
    delete_device,
    get_metric_history,
    close_incident,
    get_all_metrics,
    get_all_incidents,
    get_threshold_settings,
    update_threshold_setting,
    cleanup_old_metrics,
    get_event_logs,
)

from admin_panel.formatters import (
    METRIC_NAMES,
    make_devices_dataframe,
    make_incidents_dataframe,
    make_metrics_dataframe,
    make_export_devices_dataframe,
    make_export_metrics_dataframe,
    make_export_incidents_dataframe,
    make_thresholds_dataframe,
    make_event_logs_dataframe,
)

from admin_panel.ui.charts import (
    make_status_summary,
    make_latest_metrics_raw_dataframe,
    make_metric_history_dataframe,
    render_bar_chart,
    render_line_chart,
)


def show_overview_tab(devices, latest_metrics, theme):
    left_col, right_col = st.columns(2)

    with left_col:
        st.subheader("Состояние устройств")

        if not devices:
            st.info("Устройства пока не добавлены.")
        else:
            status_df = make_status_summary(devices)

            render_bar_chart(
                status_df,
                x_column="Статус",
                y_column="Количество",
                y_title="Количество",
                theme=theme
            )

    with right_col:
        st.subheader("Время отклика устройств")

        if not latest_metrics:
            st.info("Метрики пока не собраны.")
        else:
            metrics_df = make_latest_metrics_raw_dataframe(latest_metrics)

            response_df = metrics_df[
                metrics_df["Метрика"] == "response_time_ms"
            ].copy()

            if response_df.empty:
                st.info("Данные о времени отклика пока отсутствуют.")
            else:
                response_df["Значение"] = pd.to_numeric(
                    response_df["Значение"],
                    errors="coerce"
                )

                render_bar_chart(
                    response_df,
                    x_column="Устройство",
                    y_column="Значение",
                    y_title="мс",
                    theme=theme
                )

    st.divider()

    st.subheader("Основные системные показатели")

    if not latest_metrics:
        st.info("После первого опроса здесь появятся показатели CPU, RAM и диска.")
        return

    metrics_df = make_latest_metrics_raw_dataframe(latest_metrics)

    system_metric_names = [
        "cpu_percent",
        "memory_percent",
        "disk_percent",
    ]

    system_df = metrics_df[
        metrics_df["Метрика"].isin(system_metric_names)
    ].copy()

    if system_df.empty:
        st.info("Системные метрики пока доступны только для локального устройства.")
    else:
        system_df["Показатель"] = system_df["Метрика"].map(METRIC_NAMES)
        system_df["Значение"] = pd.to_numeric(
            system_df["Значение"],
            errors="coerce"
        )

        render_bar_chart(
            system_df,
            x_column="Показатель",
            y_column="Значение",
            y_title="%",
            theme=theme
        )


def show_devices_tab(devices):
    st.subheader("Список устройств")

    if not devices:
        st.info("Список устройств пуст.")
        return

    df_devices = make_devices_dataframe(devices)

    render_dataframe(df_devices)


def show_metrics_tab(devices, latest_metrics, theme):
    st.subheader("Последние собранные метрики")

    if not latest_metrics:
        st.info("Метрики пока не собраны. Запустите опрос устройств.")
    else:
        df_metrics = make_metrics_dataframe(latest_metrics)

        render_dataframe(df_metrics)

    st.divider()

    st.subheader("История изменения метрик")

    if not devices:
        st.info("Сначала добавьте хотя бы одно устройство.")
        return

    graph_metric_options = {
        "Время отклика": "response_time_ms",
        "Потеря пакетов": "packet_loss_percent",
        "Загрузка процессора": "cpu_percent",
        "Использование оперативной памяти": "memory_percent",
        "Использование диска": "disk_percent",
        "Скорость отправки данных": "network_sent_kb_sec",
        "Скорость приема данных": "network_received_kb_sec",
    }

    device_options = {
        f"{device[2]} — {device[1]}": device[0]
        for device in devices
    }

    col1, col2 = st.columns(2)

    with col1:
        selected_device_label = st.selectbox(
            "Устройство",
            list(device_options.keys()),
            key="history_device"
        )

    with col2:
        selected_metric_label = st.selectbox(
            "Показатель",
            list(graph_metric_options.keys()),
            key="history_metric"
        )

    selected_device_id = device_options[selected_device_label]
    selected_metric_name = graph_metric_options[selected_metric_label]

    history = get_metric_history(
        metric_name=selected_metric_name,
        device_id=selected_device_id,
        limit=100
    )

    if not history:
        st.info("История по выбранной метрике пока отсутствует.")
        return

    history_df = make_metric_history_dataframe(history)

    if history_df.empty:
        st.info("Недостаточно данных для построения графика.")
        return

    render_line_chart(
        history_df,
        x_column="Время сбора",
        y_column="Значение",
        y_title=selected_metric_label,
        theme=theme
    )


def show_incidents_tab(incidents):
    st.subheader("Открытые инциденты")

    if not incidents:
        st.success("Открытых инцидентов нет.")
        return

    df_incidents = make_incidents_dataframe(incidents)
    render_dataframe(df_incidents)

    st.divider()

    st.subheader("Закрытие инцидента вручную")

    incident_options = {
        f"#{incident[0]} — {incident[1]} — {incident[4][:80]}": incident[0]
        for incident in incidents
    }

    selected_incident_label = st.selectbox(
        "Выберите инцидент",
        list(incident_options.keys()),
        key="selected_incident_to_close"
    )

    selected_incident_id = incident_options[selected_incident_label]

    if st.button("Закрыть выбранный инцидент"):
        resolved_at = datetime.now().strftime("%d.%m.%Y %H:%M:%S")

        success, message = close_incident(
            selected_incident_id,
            resolved_at
        )

        if success:
            st.success(message)
            st.rerun()
        else:
            st.error(message)


def show_management_tab(devices):
    st.subheader("Управление устройствами")

    if not devices:
        st.info("Список устройств пуст. Сначала добавьте устройство.")
        return

    device_options = {
        f"{device[2]} — {device[1]}": device[0]
        for device in devices
    }

    selected_device_label = st.selectbox(
        "Выберите устройство",
        list(device_options.keys()),
        key="management_device"
    )

    selected_device_id = device_options[selected_device_label]

    selected_device = next(
        device for device in devices if device[0] == selected_device_id
    )

    st.markdown("### Переименование устройства")

    current_device_type = selected_device[3]

    device_type_options = DEVICE_TYPES.copy()

    if current_device_type not in device_type_options:
        device_type_options.append(current_device_type)

    current_type_index = device_type_options.index(current_device_type)

    new_device_name = st.text_input(
        "Имя устройства",
        value=selected_device[2],
        key=f"edit_device_name_{selected_device_id}"
    )

    new_device_type = st.selectbox(
        "Тип устройства",
        device_type_options,
        index=current_type_index,
        key=f"edit_device_type_{selected_device_id}"
    )

    if st.button("Сохранить изменения"):
        new_device_name = new_device_name.strip()
        new_device_type = new_device_type.strip()

        if not new_device_name or not new_device_type:
            st.warning("Имя и тип устройства не должны быть пустыми.")
        else:
            success, message = update_device(
                selected_device_id,
                new_device_name,
                new_device_type
            )

            if success:
                st.success(message)
                st.rerun()
            else:
                st.error(message)

    st.divider()

    st.markdown("### Удаление устройства")

    st.warning(
        "При удалении устройства будут удалены его метрики и связанные инциденты."
    )

    confirm_delete = st.checkbox(
        "Подтверждаю удаление выбранного устройства",
        key="confirm_delete_device"
    )

    if st.button("Удалить устройство"):
        if not confirm_delete:
            st.warning("Сначала подтвердите удаление устройства.")
        else:
            success, message = delete_device(selected_device_id)

            if success:
                st.success(message)
                st.rerun()
            else:
                st.error(message)


def dataframe_to_csv(df):
    return df.to_csv(index=False, sep=";", encoding="utf-8-sig").encode("utf-8-sig")


def show_export_tab(devices):
    st.subheader("Экспорт данных")

    st.write(
        "В этом разделе можно выгрузить данные системы в CSV-файлы для дальнейшего анализа или добавления в отчет."
    )

    all_metrics = get_all_metrics()
    all_incidents = get_all_incidents()

    df_devices = make_export_devices_dataframe(devices)
    df_metrics = make_export_metrics_dataframe(all_metrics)
    df_incidents = make_export_incidents_dataframe(all_incidents)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("### Устройства")
        st.write(f"Записей: {len(df_devices)}")

        st.download_button(
            label="Скачать устройства CSV",
            data=dataframe_to_csv(df_devices),
            file_name="devices.csv",
            mime="text/csv",
        )

    with col2:
        st.markdown("### Метрики")
        st.write(f"Записей: {len(df_metrics)}")

        st.download_button(
            label="Скачать метрики CSV",
            data=dataframe_to_csv(df_metrics),
            file_name="metrics.csv",
            mime="text/csv",
        )

    with col3:
        st.markdown("### Инциденты")
        st.write(f"Записей: {len(df_incidents)}")

        st.download_button(
            label="Скачать инциденты CSV",
            data=dataframe_to_csv(df_incidents),
            file_name="incidents.csv",
            mime="text/csv",
        )

def show_settings_tab():
    st.subheader("Настройки системы")

    st.markdown("### Пороговые значения анализа")

    thresholds = get_threshold_settings()

    if not thresholds:
        st.info("Пороговые значения пока не заданы.")
    else:
        df_thresholds = make_thresholds_dataframe(thresholds)
        render_dataframe(df_thresholds)

        threshold_options = {
            f"{threshold[1]} — {threshold[0]}": threshold
            for threshold in thresholds
        }

        selected_threshold_label = st.selectbox(
            "Выберите метрику для изменения",
            list(threshold_options.keys()),
            key="selected_threshold"
        )

        selected_threshold = threshold_options[selected_threshold_label]

        metric_name = selected_threshold[0]
        current_warning = float(selected_threshold[2])
        current_critical = float(selected_threshold[3])
        current_recommendation = selected_threshold[5] or ""

        col1, col2 = st.columns(2)

        with col1:
            warning_value = st.number_input(
                "Предупреждающий порог",
                value=current_warning,
                step=1.0,
                key=f"warning_{metric_name}"
            )

        with col2:
            critical_value = st.number_input(
                "Критический порог",
                value=current_critical,
                step=1.0,
                key=f"critical_{metric_name}"
            )

        recommendation = st.text_area(
            "Рекомендация",
            value=current_recommendation,
            key=f"recommendation_{metric_name}"
        )

        if st.button("Сохранить пороги"):
            success, message = update_threshold_setting(
                metric_name=metric_name,
                warning_value=warning_value,
                critical_value=critical_value,
                recommendation=recommendation.strip(),
            )

            if success:
                st.success(message)
                st.rerun()
            else:
                st.error(message)

    st.divider()

    st.markdown("### Очистка старых метрик")

    days = st.number_input(
        "Удалить метрики старше указанного количества дней",
        min_value=1,
        max_value=365,
        value=30,
        step=1
    )

    confirm_cleanup = st.checkbox(
        "Подтверждаю очистку старых метрик",
        key="confirm_cleanup_metrics"
    )

    if st.button("Очистить старые метрики"):
        if not confirm_cleanup:
            st.warning("Сначала подтвердите очистку метрик.")
        else:
            success, message = cleanup_old_metrics(days)

            if success:
                st.success(message)
                st.rerun()
            else:
                st.error(message)


def show_event_log_tab():
    st.subheader("Журнал событий")

    events = get_event_logs(limit=200)

    if not events:
        st.info("Журнал событий пока пуст.")
        return

    df_events = make_event_logs_dataframe(events)
    render_dataframe(df_events)