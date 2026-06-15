import pandas as pd
import altair as alt
import streamlit as st


def make_status_summary(devices):
    statuses = {
        "Доступно": 0,
        "Недоступно": 0,
        "Не проверено": 0,
    }

    for device in devices:
        status = device[4]

        if status in statuses:
            statuses[status] += 1
        else:
            statuses["Не проверено"] += 1

    return pd.DataFrame(
        {
            "Статус": list(statuses.keys()),
            "Количество": list(statuses.values()),
        }
    )


def make_latest_metrics_raw_dataframe(latest_metrics):
    return pd.DataFrame(
        latest_metrics,
        columns=[
            "Устройство",
            "IP-адрес",
            "Метрика",
            "Значение",
            "Единица",
            "Время сбора",
        ]
    )


def make_metric_history_dataframe(history):
    history_df = pd.DataFrame(
        history,
        columns=[
            "Устройство",
            "IP-адрес",
            "Метрика",
            "Значение",
            "Единица",
            "Время сбора",
        ]
    )

    history_df["Время сбора"] = pd.to_datetime(
        history_df["Время сбора"],
        format="%d.%m.%Y %H:%M:%S",
        errors="coerce"
    )

    history_df["Значение"] = pd.to_numeric(
        history_df["Значение"],
        errors="coerce"
    )

    history_df = history_df.dropna(subset=["Время сбора", "Значение"])
    history_df = history_df.sort_values("Время сбора")

    return history_df


def get_chart_palette(theme: str):
    if theme == "light":
        return {
            "background": "#f8fafc",
            "text": "#0f172a",
            "grid": "#cbd5e1",
            "axis": "#64748b",
            "bar": "#2563eb",
            "line": "#2563eb",
            "point": "#ef4444",
        }

    return {
        "background": "#020617",
        "text": "#f8fafc",
        "grid": "#334155",
        "axis": "#94a3b8",
        "bar": "#3b82f6",
        "line": "#60a5fa",
        "point": "#ef4444",
    }


def apply_chart_theme(chart, theme: str):
    palette = get_chart_palette(theme)

    return (
        chart
        .properties(
            height=320,
            background=palette["background"]
        )
        .configure_view(
            strokeWidth=0
        )
        .configure_axis(
            labelColor=palette["text"],
            titleColor=palette["text"],
            domainColor=palette["axis"],
            tickColor=palette["axis"],
            gridColor=palette["grid"]
        )
    )


def render_bar_chart(
    df: pd.DataFrame,
    x_column: str,
    y_column: str,
    y_title: str,
    theme: str,
):
    palette = get_chart_palette(theme)

    chart = (
        alt.Chart(df)
        .mark_bar(
            color=palette["bar"],
            cornerRadiusTopLeft=6,
            cornerRadiusTopRight=6
        )
        .encode(
            x=alt.X(
                f"{x_column}:N",
                title=None,
                sort=None,
                axis=alt.Axis(
                    labelAngle=0,
                    labelLimit=130
                )
            ),
            y=alt.Y(
                f"{y_column}:Q",
                title=y_title,
                scale=alt.Scale(zero=True)
            ),
            tooltip=[
                alt.Tooltip(f"{x_column}:N", title=x_column),
                alt.Tooltip(f"{y_column}:Q", title=y_title),
            ]
        )
    )

    st.altair_chart(
        apply_chart_theme(chart, theme),
        use_container_width=True
    )


def render_line_chart(
    df: pd.DataFrame,
    x_column: str,
    y_column: str,
    y_title: str,
    theme: str,
):
    palette = get_chart_palette(theme)

    line = (
        alt.Chart(df)
        .mark_line(
            color=palette["line"],
            strokeWidth=3
        )
        .encode(
            x=alt.X(
                f"{x_column}:T",
                title=None
            ),
            y=alt.Y(
                f"{y_column}:Q",
                title=y_title,
                scale=alt.Scale(zero=False)
            ),
            tooltip=[
                alt.Tooltip(f"{x_column}:T", title=x_column),
                alt.Tooltip(f"{y_column}:Q", title=y_title),
            ]
        )
    )

    points = (
        alt.Chart(df)
        .mark_circle(
            color=palette["point"],
            size=55
        )
        .encode(
            x=alt.X(f"{x_column}:T"),
            y=alt.Y(f"{y_column}:Q"),
            tooltip=[
                alt.Tooltip(f"{x_column}:T", title=x_column),
                alt.Tooltip(f"{y_column}:Q", title=y_title),
            ]
        )
    )

    chart = line + points

    st.altair_chart(
        apply_chart_theme(chart, theme),
        use_container_width=True
    )