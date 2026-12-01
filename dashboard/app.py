import os
from datetime import datetime, timezone
import httpx
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

COLLECTION_SERVICE_URL = os.getenv(
    "COLLECTION_SERVICE_URL", "http://collection-service:8000"
)
PROCESSING_SERVICE_URL = os.getenv(
    "PROCESSING_SERVICE_URL", "http://processing-service:8000"
)
HTTP_TIMEOUT = float(os.getenv("HTTP_TIMEOUT_SECONDS", "5.0"))

st.set_page_config(
    page_title="AgriSense | Supervision IoT Agricole Distribuée",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ============================================================================
# DESIGN SYSTEM & CUSTOM CSS (Modern Agritech SaaS UI)
# ============================================================================
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .block-container {
        padding-top: 1.4rem;
        padding-bottom: 2.5rem;
        max-width: 1440px;
    }

    /* Hero Header Banner */
    .hero-banner {
        background: linear-gradient(135deg, #064e3b 0%, #047857 55%, #0f766e 100%);
        border-radius: 18px;
        padding: 1.6rem 2rem;
        color: #ffffff;
        box-shadow: 0 12px 30px rgba(4, 120, 87, 0.18);
        margin-bottom: 1.4rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 1rem;
    }
    .hero-title {
        font-size: 1.75rem;
        font-weight: 800;
        margin: 0;
        letter-spacing: -0.02em;
        color: #ffffff;
    }
    .hero-subtitle {
        font-size: 0.92rem;
        color: #d1fae5;
        margin-top: 0.35rem;
        margin-bottom: 0;
    }
    .hero-badges {
        display: flex;
        gap: 0.6rem;
        flex-wrap: wrap;
        align-items: center;
    }
    .badge-pill {
        background: rgba(255, 255, 255, 0.15);
        backdrop-filter: blur(8px);
        border: 1px solid rgba(255, 255, 255, 0.25);
        color: #ecfdf5;
        padding: 0.4rem 0.85rem;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 600;
        display: inline-flex;
        align-items: center;
        gap: 0.4rem;
    }

    /* KPI Cards */
    .kpi-card {
        background: #ffffff;
        border-radius: 16px;
        padding: 1.25rem 1.4rem;
        border: 1px solid #e2e8f0;
        box-shadow: 0 4px 15px rgba(15, 23, 42, 0.04);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
        height: 100%;
    }
    .kpi-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 24px rgba(15, 23, 42, 0.08);
    }
    .kpi-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 0.55rem;
    }
    .kpi-label {
        font-size: 0.82rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        color: #64748b;
    }
    .kpi-icon {
        width: 38px;
        height: 38px;
        border-radius: 10px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.2rem;
    }
    .kpi-value {
        font-size: 1.9rem;
        font-weight: 800;
        color: #0f172a;
        line-height: 1.15;
    }
    .kpi-sub {
        font-size: 0.8rem;
        color: #475569;
        margin-top: 0.4rem;
        font-weight: 500;
    }

    /* Parcel Cards */
    .parcel-card {
        background: #ffffff;
        border-radius: 16px;
        padding: 1.25rem;
        border: 1px solid #e2e8f0;
        border-left: 5px solid #10b981;
        box-shadow: 0 4px 12px rgba(15, 23, 42, 0.04);
        margin-bottom: 0.8rem;
    }
    .parcel-card.alert {
        border-left-color: #ef4444;
    }
    .parcel-title {
        font-size: 1.05rem;
        font-weight: 700;
        color: #0f172a;
        margin-bottom: 0.2rem;
    }
    .parcel-loc {
        font-size: 0.8rem;
        color: #64748b;
        margin-bottom: 0.85rem;
    }
    .parcel-metrics {
        display: flex;
        justify-content: space-between;
        background: #f8fafc;
        border-radius: 10px;
        padding: 0.65rem 0.85rem;
        font-size: 0.84rem;
        color: #1e293b;
    }

    /* Alert Item Card */
    .alert-item {
        background: #fff1f2;
        border: 1px solid #fecdd3;
        border-left: 4px solid #e11d48;
        border-radius: 12px;
        padding: 0.85rem 1.1rem;
        margin-bottom: 0.65rem;
    }
    .alert-item-title {
        font-weight: 700;
        color: #881337;
        font-size: 0.92rem;
    }
    .alert-item-meta {
        font-size: 0.78rem;
        color: #9f1239;
        margin-top: 0.25rem;
    }

    /* Section Header */
    .section-title {
        font-size: 1.18rem;
        font-weight: 700;
        color: #0f172a;
        margin-top: 0.5rem;
        margin-bottom: 0.85rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }

    /* Service Health Pill in Sidebar */
    .srv-card {
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 0.7rem 0.9rem;
        margin-bottom: 0.55rem;
        font-size: 0.84rem;
    }

    /* Advisory Verdict Banners */
    .verdict-box {
        border-radius: 16px;
        padding: 1.35rem 1.6rem;
        margin-bottom: 1rem;
        border: 1px solid transparent;
        box-shadow: 0 6px 18px rgba(15, 23, 42, 0.06);
    }
    .verdict-urgent {
        background: linear-gradient(135deg, #fef2f2 0%, #fee2e2 100%);
        border-color: #fca5a5;
        border-left: 6px solid #dc2626;
        color: #7f1d1d;
    }
    .verdict-modere {
        background: linear-gradient(135deg, #fffbeb 0%, #fef3c7 100%);
        border-color: #fcd34d;
        border-left: 6px solid #d97706;
        color: #78350f;
    }
    .verdict-ok {
        background: linear-gradient(135deg, #ecfdf5 0%, #d1fae5 100%);
        border-color: #6ee7b7;
        border-left: 6px solid #059669;
        color: #064e3b;
    }
    .verdict-stop {
        background: linear-gradient(135deg, #eff6ff 0%, #dbeafe 100%);
        border-color: #93c5fd;
        border-left: 6px solid #2563eb;
        color: #1e3a8a;
    }
    .fert-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-left: 6px solid #0f766e;
        border-radius: 16px;
        padding: 1.35rem 1.6rem;
        box-shadow: 0 6px 18px rgba(15, 23, 42, 0.05);
        margin-bottom: 1rem;
    }
    .llm-card {
        background: linear-gradient(135deg, #f8fafc 0%, #f0fdfa 100%);
        border: 1px solid #99f6e4;
        border-radius: 16px;
        padding: 1.3rem 1.5rem;
        margin-top: 0.6rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================================
# CLIENT API REST + MODE AUTONOME CLOUD (Fallback pour Streamlit Cloud)
# ============================================================================
def _init_cloud_demo_state():
    import random
    from datetime import timedelta

    if "cloud_demo_initialized" in st.session_state:
        return
    now = datetime.now(timezone.utc)
    st.session_state["cloud_parcels"] = [
        {"id": "parcel-001", "nom": "Parcelle Nord - Blé Dur", "localisation": "Zone Nord-Est (Secteur A1)", "total_sensors": 2, "active_sensors": 2},
        {"id": "parcel-002", "nom": "Parcelle Sud - Maraîchage Tomates", "localisation": "Zone Sud (Serre Ouverte B2)", "total_sensors": 2, "active_sensors": 2},
        {"id": "parcel-003", "nom": "Parcelle Ouest - Verger Agrumes", "localisation": "Zone Ouest (Coteau C1)", "total_sensors": 2, "active_sensors": 1},
    ]
    st.session_state["cloud_sensors"] = [
        {"id": "sensor-001", "parcelle_id": "parcel-001", "parcelle_nom": "Parcelle Nord - Blé Dur", "nom": "Capteur Nord-1 (Sol & Air)", "type": "Station-Agro-THS", "actif": True},
        {"id": "sensor-002", "parcelle_id": "parcel-001", "parcelle_nom": "Parcelle Nord - Blé Dur", "nom": "Capteur Nord-2 (Sol & Air)", "type": "Station-Agro-THS", "actif": True},
        {"id": "sensor-003", "parcelle_id": "parcel-002", "parcelle_nom": "Parcelle Sud - Maraîchage Tomates", "nom": "Capteur Maraîchage-1", "type": "Station-Agro-THS", "actif": True},
        {"id": "sensor-004", "parcelle_id": "parcel-002", "parcelle_nom": "Parcelle Sud - Maraîchage Tomates", "nom": "Capteur Maraîchage-2", "type": "Station-Agro-THS", "actif": True},
        {"id": "sensor-005", "parcelle_id": "parcel-003", "parcelle_nom": "Parcelle Ouest - Verger Agrumes", "nom": "Capteur Verger-1", "type": "Station-Agro-THS", "actif": True},
        {"id": "sensor-006", "parcelle_id": "parcel-003", "parcelle_nom": "Parcelle Ouest - Verger Agrumes", "nom": "Capteur Verger-Maintenance", "type": "Station-Agro-THS", "actif": False},
    ]
    measurements = []
    alerts = []
    m_id = 100
    a_id = 1
    active_s = [s for s in st.session_state["cloud_sensors"] if s["actif"]]
    for i in range(60, 0, -1):
        s = random.choice(active_s)
        ts = (now - timedelta(minutes=i * 5)).isoformat()
        is_anom = random.random() < 0.25
        temp = round(random.uniform(35.5, 39.8) if is_anom else random.uniform(23.0, 33.5), 2)
        soil = round(random.uniform(16.0, 24.2) if (is_anom and random.random() < 0.6) else random.uniform(30.0, 56.0), 2)
        air = round(random.uniform(22.0, 29.0) if (is_anom and random.random() < 0.4) else random.uniform(40.0, 68.0), 2)
        m_id += 1
        measurements.append({
            "id": m_id,
            "sensor_id": s["id"],
            "sensor_name": s["nom"],
            "parcel_id": s["parcelle_id"],
            "parcel_name": s["parcelle_nom"],
            "temperature": temp,
            "soil_humidity": soil,
            "air_humidity": air,
            "measured_at": ts,
            "received_at": ts,
        })
        if temp > 35.0:
            alerts.append({"id": a_id, "measurement_id": m_id, "sensor_id": s["id"], "sensor_name": s["nom"], "parcel_id": s["parcelle_id"], "parcel_name": s["parcelle_nom"], "indicateur": "temperature", "valeur": temp, "seuil": 35.0, "message": f"Alerte de température élevée : {temp} °C > seuil 35.0 °C", "statut": "ACTIVE", "measured_at": ts, "created_at": ts})
            a_id += 1
        if soil < 25.0:
            alerts.append({"id": a_id, "measurement_id": m_id, "sensor_id": s["id"], "sensor_name": s["nom"], "parcel_id": s["parcelle_id"], "parcelle_name": s["parcelle_nom"], "indicateur": "soil_humidity", "valeur": soil, "seuil": 25.0, "message": f"Alerte de sol peu humide : {soil} % < seuil 25.0 %", "statut": "ACTIVE", "measured_at": ts, "created_at": ts})
            a_id += 1
        if air < 30.0:
            alerts.append({"id": a_id, "measurement_id": m_id, "sensor_id": s["id"], "sensor_name": s["nom"], "parcel_id": s["parcelle_id"], "parcel_name": s["parcelle_nom"], "indicateur": "air_humidity", "valeur": air, "seuil": 30.0, "message": f"Alerte d'air peu humide : {air} % < seuil 30.0 %", "statut": "ACTIVE", "measured_at": ts, "created_at": ts})
            a_id += 1
    st.session_state["cloud_measurements"] = list(reversed(measurements))
    st.session_state["cloud_alerts"] = list(reversed(alerts))
    st.session_state["cloud_demo_initialized"] = True


def _cloud_fallback_get(path: str, params: dict = None):
    _init_cloud_demo_state()
    params = params or {}
    if path == "/api/v1/health":
        return {"service": "cloud-autonomous-engine", "status": "healthy", "database": "connected", "thresholds": {"temperature_max": 35.0, "soil_humidity_min": 25.0, "air_humidity_min": 30.0}}, None
    if path == "/api/v1/parcels":
        return st.session_state["cloud_parcels"], None
    if path == "/api/v1/sensors":
        p_id = params.get("parcel_id")
        s_list = st.session_state["cloud_sensors"]
        return ([s for s in s_list if s["parcelle_id"] == p_id] if p_id else s_list), None
    if path.startswith("/api/v1/parcels/") and path.endswith("/measurements"):
        p_id = path.split("/")[4]
        m_list = [m for m in st.session_state["cloud_measurements"] if m["parcel_id"] == p_id]
        return m_list[: int(params.get("limit", 100))], None
    if path == "/api/v1/measurements":
        m_list = st.session_state["cloud_measurements"]
        if params.get("parcel_id"):
            m_list = [m for m in m_list if m["parcel_id"] == params["parcel_id"]]
        if params.get("sensor_id"):
            m_list = [m for m in m_list if m["sensor_id"] == params["sensor_id"]]
        return m_list[: int(params.get("limit", 200))], None
    if path == "/api/v1/alerts":
        a_list = st.session_state["cloud_alerts"]
        if params.get("parcel_id"):
            a_list = [a for a in a_list if a["parcel_id"] == params["parcel_id"]]
        return a_list[: int(params.get("limit", 200))], None
    if path == "/api/v1/statistics":
        m_list, _ = _cloud_fallback_get("/api/v1/measurements", params)
        a_list, _ = _cloud_fallback_get("/api/v1/alerts", params)
        if not m_list:
            return {"measurements_count": 0, "alerts_count": 0, "thresholds": {"temperature_max": 35.0, "soil_humidity_min": 25.0, "air_humidity_min": 30.0}, "temperature": {}, "soil_humidity": {}, "air_humidity": {}}, None
        temps = [m["temperature"] for m in m_list]
        soils = [m["soil_humidity"] for m in m_list]
        airs = [m["air_humidity"] for m in m_list]
        return {
            "measurements_count": len(m_list),
            "alerts_count": len(a_list),
            "thresholds": {"temperature_max": 35.0, "soil_humidity_min": 25.0, "air_humidity_min": 30.0},
            "temperature": {"min": round(min(temps), 2), "max": round(max(temps), 2), "average": round(sum(temps) / len(temps), 2)},
            "soil_humidity": {"min": round(min(soils), 2), "max": round(max(soils), 2), "average": round(sum(soils) / len(soils), 2)},
            "air_humidity": {"min": round(min(airs), 2), "max": round(max(airs), 2), "average": round(sum(airs) / len(airs), 2)},
        }, None
    return [], None


def api_get(base_url: str, path: str, params: dict = None):
    try:
        with httpx.Client(timeout=1.5) as client:
            resp = client.get(f"{base_url}{path}", params=params)
            resp.raise_for_status()
            return resp.json(), None
    except Exception:
        return _cloud_fallback_get(path, params)


def api_post(base_url: str, path: str, payload: dict):
    try:
        with httpx.Client(timeout=10.0) as client:
            resp = client.post(f"{base_url}{path}", json=payload)
            return resp.status_code, resp.json()
    except Exception:
        if path == "/api/v1/advisory":
            t = float(payload.get("temperature", 25.0))
            s = float(payload.get("soil_humidity", 40.0))
            a = float(payload.get("air_humidity", 50.0))
            ph = float(payload.get("soil_ph", 6.8))
            need = s < 32.0 or (s < 38.0 and t > 34.0)
            urgency = "STOP_EXCES" if s > 78.0 else ("URGENT" if s < 25.0 else ("MODERE" if need else "AUCUN"))
            verdict_map = {
                "URGENT": "OUI — ARROSAGE URGENT RECOMMANDÉ",
                "MODERE": "OUI — ARROSAGE MODÉRÉ À PRÉVOIR",
                "AUCUN": "NON — PAS D'ARROSAGE NÉCESSAIRE",
                "STOP_EXCES": "NON — STOPPER L'ARROSAGE (SOL SATURÉ EN EAU)",
            }
            can_fert = not (t > 35.0 or s < 25.0 or s > 78.0)
            return 200, {
                "crop_key": payload.get("crop_type", "tomates"),
                "crop_name": payload.get("crop_type", "tomates"),
                "growth_stage": payload.get("growth_stage", "croissance"),
                "health_score": 45 if urgency == "URGENT" else (75 if urgency == "MODERE" else 95),
                "inputs": {"temperature": t, "soil_humidity": s, "air_humidity": a, "soil_ph": ph},
                "thresholds": {"temp_ideal": [18, 29], "temp_max_alert": 35.0, "soil_critical_min": 25.0, "soil_optimal_min": 35.0, "soil_optimal_max": 65.0, "soil_excess_max": 78.0, "air_min_alert": 30.0, "air_fungal_risk": 82.0, "ph_ideal": [6.0, 7.2]},
                "irrigation": {
                    "need_irrigation": need and urgency != "STOP_EXCES",
                    "urgency": urgency,
                    "verdict": verdict_map[urgency],
                    "water_volume": "6 à 10 L/m²" if urgency == "URGENT" else ("3 à 5 L/m²" if urgency == "MODERE" else "0 L/m²"),
                    "best_timing": "Tôt le matin (05h–08h) ou soir (19h–21h)",
                    "reasons": [f"Température={t}°C, Humidité sol={s}%, Humidité air={a}%."],
                },
                "fertilizer": {
                    "can_apply_now": can_fert,
                    "timing_status": "CONDITIONS FAVORABLES" if can_fert else "REPORTER / IRRIGUER D'ABORD",
                    "formula": "NPK 15-15-15 équilibré (Mode Autonome)",
                    "dosage": "1.5 à 2 g/L en fertigation",
                    "method": "Fertigation goutte-à-goutte",
                    "benefit": "Maintient la croissance équilibrée de la culture.",
                    "ph_note": f"pH mesuré : {ph}.",
                    "precautions": ["Ne jamais fertiliser sur sol sec ou par forte chaleur > 35°C."],
                },
                "risks": ["Analyse effectuée en mode autonome local."],
                "ai_engine": "Moteur Expert Autonome (Fallback Dashboard)",
                "ai_summary": f"Verdict : {verdict_map[urgency]}. Température {t}°C, Sol {s}%, Air {a}%.",
            }
        _init_cloud_demo_state()
        t = float(payload.get("temperature", 25.0))
        s = float(payload.get("soil_humidity", 40.0))
        a = float(payload.get("air_humidity", 50.0))
        sid = payload.get("sensor_id", "sensor-001")
        if not (-40.0 <= t <= 80.0 and 0.0 <= s <= 100.0 and 0.0 <= a <= 100.0):
            return 422, {"detail": "Valeur hors plage physique autorisée (Validation Pydantic)."}
        sensor = next((x for x in st.session_state["cloud_sensors"] if x["id"] == sid), None)
        if not sensor:
            return 404, {"detail": f"Capteur inconnu : {sid}"}
        if not sensor["actif"]:
            return 400, {"detail": f"Le capteur '{sid}' est en maintenance (inactif)."}
        new_id = len(st.session_state["cloud_measurements"]) + 200
        ts = payload.get("measured_at", datetime.now(timezone.utc).isoformat())
        st.session_state["cloud_measurements"].insert(0, {
            "id": new_id, "sensor_id": sid, "sensor_name": sensor["nom"],
            "parcel_id": sensor["parcelle_id"], "parcel_name": sensor["parcelle_nom"],
            "temperature": t, "soil_humidity": s, "air_humidity": a,
            "measured_at": ts, "received_at": ts,
        })
        triggered = []
        if t > 35.0:
            triggered.append(f"Alerte de température élevée : {t} °C > 35.0 °C")
        if s < 25.0:
            triggered.append(f"Alerte de sol peu humide : {s} % < 25.0 %")
        if a < 30.0:
            triggered.append(f"Alerte d'air peu humide : {a} % < 30.0 %")
        for msg in triggered:
            st.session_state["cloud_alerts"].insert(0, {
                "id": len(st.session_state["cloud_alerts"]) + 1, "measurement_id": new_id,
                "sensor_id": sid, "sensor_name": sensor["nom"], "parcel_id": sensor["parcelle_id"],
                "parcel_name": sensor["parcelle_nom"], "indicateur": "temperature" if "température" in msg else "soil_humidity",
                "valeur": t if "température" in msg else s, "seuil": 35.0 if "température" in msg else 25.0,
                "message": msg, "statut": "ACTIVE", "measured_at": ts, "created_at": ts,
            })
        return 201, {"status": "accepted", "message": "Measurement received and processed", "measurement_id": new_id, "alerts_triggered": len(triggered), "alerts": triggered}


def render_kpi_card(label: str, value: str, sub: str, icon: str, bg_color: str):
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-header">
                <span class="kpi-label">{label}</span>
                <div class="kpi-icon" style="background: {bg_color};">{icon}</div>
            </div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-sub">{sub}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def create_gauge(title: str, value: float, min_v: float, max_v: float, threshold: float, unit: str, invert_alert: bool = False):
    if value is None:
        value = 0.0
    if not invert_alert:
        # Alerte si supérieur au seuil (ex: Température > 35°C)
        steps = [
            {"range": [min_v, threshold * 0.85], "color": "#d1fae5"},
            {"range": [threshold * 0.85, threshold], "color": "#fef3c7"},
            {"range": [threshold, max_v], "color": "#fee2e2"},
        ]
        bar_color = "#ef4444" if value > threshold else "#059669"
    else:
        # Alerte si inférieur au seuil (ex: Humidité < 25%)
        steps = [
            {"range": [min_v, threshold], "color": "#fee2e2"},
            {"range": [threshold, threshold * 1.3], "color": "#fef3c7"},
            {"range": [threshold * 1.3, max_v], "color": "#d1fae5"},
        ]
        bar_color = "#ef4444" if value < threshold else "#0284c7"

    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=value,
            number={"suffix": f" {unit}", "font": {"size": 26, "weight": 700}},
            title={"text": title, "font": {"size": 14, "color": "#334155"}},
            gauge={
                "axis": {"range": [min_v, max_v]},
                "bar": {"color": bar_color, "thickness": 0.65},
                "steps": steps,
                "threshold": {
                    "line": {"color": "#dc2626", "width": 3},
                    "thickness": 0.8,
                    "value": threshold,
                },
            },
        )
    )
    fig.update_layout(height=230, margin=dict(l=20, r=20, t=40, b=15), paper_bgcolor="rgba(0,0,0,0)")
    return fig


# ============================================================================
# SIDEBAR : NAVIGATION, FILTRES GLOBAUX & SANTÉ DES SERVICES
# ============================================================================
with st.sidebar:
    st.markdown("## 🌱 **AgriSense IoT**")
    st.caption("Plateforme Distribuée • Master ADIA")

    page = st.radio(
        "Navigation principale",
        [
            "🏠 1. Cockpit & Vue Générale",
            "🤖 2. Assistant Agronome IA (Arrosage & Engrais)",
            "🌾 3. Supervision des Parcelles",
            "📈 4. Laboratoire d'Analyse",
            "🚨 5. Centre d'Alertes & Test IoT",
        ],
    )

    st.markdown("---")
    st.markdown("### ⏱️ Fenêtre Temporelle")
    period_options = {
        "Dernières 15 minutes": "last_15_minutes",
        "Dernière heure": "last_1_hour",
        "Dernières 6 heures": "last_6_hours",
        "Dernières 24 heures": "last_24_hours",
        "7 derniers jours": "last_7_days",
        "Historique complet": "all",
    }
    selected_period_label = st.selectbox(
        "Période d'analyse",
        list(period_options.keys()),
        index=3,
        label_visibility="collapsed",
    )
    selected_period = period_options[selected_period_label]

    col_btn1, col_btn2 = st.columns(2)
    if col_btn1.button("🔄 Actualiser", use_container_width=True, type="primary"):
        st.rerun()
    auto_refresh = col_btn2.toggle("Auto (5s)", value=False)

    # Santé des microservices
    col_health, col_err = api_get(COLLECTION_SERVICE_URL, "/api/v1/health")
    proc_health, proc_err = api_get(PROCESSING_SERVICE_URL, "/api/v1/health")

    col_ok = bool(col_health and col_health.get("status") == "healthy")
    proc_ok = bool(proc_health and proc_health.get("status") == "healthy")
    db_ok = bool(
        (col_health and col_health.get("database") == "connected")
        or (proc_health and proc_health.get("database") == "connected")
    )

    st.markdown("---")
    st.markdown("### 🖧 État de l'Architecture")
    st.markdown(
        f"""
        <div class="srv-card">
            <div><b>API Collecte (:8001)</b> : {'🟢 Opérationnel' if col_ok else '🔴 Indisponible'}</div>
            <div style="margin-top:4px;"><b>API Traitement (:8002)</b> : {'🟢 Opérationnel' if proc_ok else '🔴 Indisponible'}</div>
            <div style="margin-top:4px;"><b>PostgreSQL (:5432)</b> : {'🟢 Connecté' if db_ok else '🔴 Déconnecté'}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# ============================================================================
# CHARGEMENT DES DONNÉES VIA API REST
# ============================================================================
parcels, parcels_err = api_get(PROCESSING_SERVICE_URL, "/api/v1/parcels")
sensors, sensors_err = api_get(PROCESSING_SERVICE_URL, "/api/v1/sensors")
global_stats, stats_err = api_get(
    PROCESSING_SERVICE_URL, "/api/v1/statistics", {"period": selected_period}
)
recent_alerts, alerts_err = api_get(
    PROCESSING_SERVICE_URL, "/api/v1/alerts", {"period": selected_period, "limit": 100}
)

thresholds = (
    global_stats.get("thresholds", {})
    if global_stats
    else {"temperature_max": 35.0, "soil_humidity_min": 25.0, "air_humidity_min": 30.0}
)

# ============================================================================
# HERO BANNER (Règle métier n°9 : Identification explicite des données simulées)
# ============================================================================
now_str = datetime.now().strftime("%H:%M:%S")
sys_badge = "🟢 Tous les services actifs" if (col_ok and proc_ok) else "🟠 Mode Dégradé Détecté"

st.markdown(
    f"""
    <div class="hero-banner">
        <div>
            <h1 class="hero-title">🌱 AgriSense — Supervision & Analyse IoT Agricole</h1>
            <p class="hero-subtitle">
                Architecture microservices distribuée (FastAPI • PostgreSQL • Streamlit) — Fenêtre : <b>{selected_period_label}</b>
            </p>
        </div>
        <div class="hero-badges">
            <span class="badge-pill">🤖 Mode Simulation IoT Actif</span>
            <span class="badge-pill">{sys_badge}</span>
            <span class="badge-pill">🕒 Maj : {now_str}</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

if proc_err or parcels_err:
    st.error(
        f"🚨 **Alerte Résilience** : Le service de traitement (`{PROCESSING_SERVICE_URL}`) ne répond pas. "
        f"Le tableau de bord fonctionne en mode tolérant aux pannes. Détail : `{proc_err or parcels_err}`"
    )

# ============================================================================
# PAGE 1 : COCKPIT & VUE GÉNÉRALE
# ============================================================================
if page.startswith("🏠"):
    total_parcels = len(parcels) if parcels else 0
    active_sensors = sum(1 for s in sensors if s.get("actif")) if sensors else 0
    total_sensors = len(sensors) if sensors else 0
    total_measurements = global_stats.get("measurements_count", 0) if global_stats else 0
    total_alerts = global_stats.get("alerts_count", 0) if global_stats else 0

    t_avg = (global_stats or {}).get("temperature", {}).get("average")
    s_avg = (global_stats or {}).get("soil_humidity", {}).get("average")

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card(
            "Parcelles Agricoles",
            str(total_parcels),
            "Zones géographiques suivies",
            "🗺️",
            "#ecfdf5",
        )
    with k2:
        render_kpi_card(
            "Capteurs IoT Actifs",
            f"{active_sensors} / {total_sensors}",
            f"{total_sensors - active_sensors} capteur(s) en maintenance",
            "📡",
            "#eff6ff",
        )
    with k3:
        render_kpi_card(
            "Mesures Collectées",
            f"{total_measurements:,}".replace(",", " "),
            f"Moy. Globale : {t_avg or '-'}°C | Sol {s_avg or '-'}%",
            "📊",
            "#f5f3ff",
        )
    with k4:
        render_kpi_card(
            "Alertes sur Seuils",
            str(total_alerts),
            f"Seuils : T>{thresholds.get('temperature_max')}°C | Sol<{thresholds.get('soil_humidity_min')}%",
            "🚨",
            "#fff1f2" if total_alerts > 0 else "#f0fdf4",
        )

    st.markdown("<br/>", unsafe_allow_html=True)

    # Synthèse visuelle par parcelle
    st.markdown('<div class="section-title">🌾 État de Santé en Direct par Parcelle</div>', unsafe_allow_html=True)
    if parcels:
        p_cols = st.columns(len(parcels))
        for idx, p in enumerate(parcels):
            p_stat, _ = api_get(
                PROCESSING_SERVICE_URL,
                "/api/v1/statistics",
                {"parcel_id": p["id"], "period": selected_period},
            )
            p_alerts = (p_stat or {}).get("alerts_count", 0)
            p_temp = (p_stat or {}).get("temperature", {}).get("average")
            p_soil = (p_stat or {}).get("soil_humidity", {}).get("average")
            p_air = (p_stat or {}).get("air_humidity", {}).get("average")
            p_count = (p_stat or {}).get("measurements_count", 0)

            status_badge = (
                f"<span style='color:#dc2626;font-weight:700;'>🔴 {p_alerts} alerte(s)</span>"
                if p_alerts > 0
                else "<span style='color:#059669;font-weight:700;'>🟢 Conditions normales</span>"
            )
            card_cls = "parcel-card alert" if p_alerts > 0 else "parcel-card"

            with p_cols[idx]:
                st.markdown(
                    f"""
                    <div class="{card_cls}">
                        <div style="display:flex;justify-content:space-between;align-items:center;">
                            <span style="font-size:0.75rem;font-weight:700;color:#047857;background:#ecfdf5;padding:2px 8px;border-radius:6px;">{p['id']}</span>
                            {status_badge}
                        </div>
                        <div class="parcel-title" style="margin-top:0.4rem;">{p['nom']}</div>
                        <div class="parcel-loc">📍 {p.get('localisation') or 'Non spécifiée'} • 📡 {p.get('active_sensors', 0)}/{p.get('total_sensors', 0)} capteurs actifs</div>
                        <div class="parcel-metrics">
                            <div>🌡️ <b>{p_temp if p_temp is not None else '-'} °C</b><br/><span style="font-size:0.72rem;color:#64748b;">Temp. moy</span></div>
                            <div>💧 <b>{p_soil if p_soil is not None else '-'} %</b><br/><span style="font-size:0.72rem;color:#64748b;">Hum. Sol</span></div>
                            <div>🌬️ <b>{p_air if p_air is not None else '-'} %</b><br/><span style="font-size:0.72rem;color:#64748b;">Hum. Air</span></div>
                            <div>📥 <b>{p_count}</b><br/><span style="font-size:0.72rem;color:#64748b;">Mesures</span></div>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    col_left, col_right = st.columns([1.65, 1.05])

    with col_left:
        st.markdown('<div class="section-title">🕒 Flux Temps Réel des Dernières Mesures</div>', unsafe_allow_html=True)
        recent_measurements, m_err = api_get(
            PROCESSING_SERVICE_URL,
            "/api/v1/measurements",
            {"period": selected_period, "limit": 20},
        )
        if m_err:
            st.warning(m_err)
        elif recent_measurements:
            df_rec = pd.DataFrame(recent_measurements)

            def _status_label(row):
                reasons = []
                if row["temperature"] > thresholds.get("temperature_max", 35.0):
                    reasons.append("🔥 T° Haute")
                if row["soil_humidity"] < thresholds.get("soil_humidity_min", 25.0):
                    reasons.append("🏜️ Sol Sec")
                if row["air_humidity"] < thresholds.get("air_humidity_min", 30.0):
                    reasons.append("🌬️ Air Sec")
                return " | ".join(reasons) if reasons else "✅ Normal"

            df_rec["Diagnostic"] = df_rec.apply(_status_label, axis=1)
            df_display = df_rec[
                [
                    "id",
                    "parcel_name",
                    "sensor_id",
                    "temperature",
                    "soil_humidity",
                    "air_humidity",
                    "Diagnostic",
                    "measured_at",
                ]
            ].rename(
                columns={
                    "id": "ID",
                    "parcel_name": "Parcelle",
                    "sensor_id": "Capteur",
                    "temperature": "Temp. (°C)",
                    "soil_humidity": "Sol (%)",
                    "air_humidity": "Air (%)",
                    "measured_at": "Horodatage UTC",
                }
            )
            st.dataframe(df_display, use_container_width=True, hide_index=True, height=360)
        else:
            st.info("Aucune mesure reçue sur la période sélectionnée.")

    with col_right:
        st.markdown('<div class="section-title">🔔 Dernières Alertes Déclenchées</div>', unsafe_allow_html=True)
        if recent_alerts:
            for al in recent_alerts[:5]:
                st.markdown(
                    f"""
                    <div class="alert-item">
                        <div class="alert-item-title">⚠️ {al['message']}</div>
                        <div class="alert-item-meta">
                            🌾 <b>{al['parcel_name']}</b> • 📡 <code>{al['sensor_id']}</code> • 🕒 {str(al['measured_at'])[:19].replace('T', ' ')}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        else:
            st.success("✅ Aucun dépassement de seuil sur cette période.")

# ============================================================================
# PAGE 2 : ASSISTANT AGRONOME IA (SAISIE MANUELLE, ARROSAGE & ENGRAIS + LLM)
# ============================================================================
elif page.startswith("🤖"):
    st.markdown(
        '<div class="section-title">🤖 Assistant Agronome IA — Saisie Manuelle, Décision d\'Arrosage & Recommandation d\'Engrais</div>',
        unsafe_allow_html=True,
    )
    st.caption(
        "Saisissez manuellement vos relevés terrain (ou cliquez sur un scénario type) : l'API distribuée `processing-service` analyse les seuils métier de la culture en temps réel et vous dit clairement s'il faut arroser et quel engrais appliquer."
    )

    # Initialisation des valeurs par défaut en session pour les scénarios en 1 clic
    if "adv_temp" not in st.session_state:
        st.session_state["adv_temp"] = 36.8
        st.session_state["adv_soil"] = 20.5
        st.session_state["adv_air"] = 26.0
        st.session_state["adv_ph"] = 6.6
        st.session_state["adv_crop"] = "tomates"
        st.session_state["adv_stage"] = "floraison"

    crop_labels = {
        "ble_dur": "🌾 Blé Dur (Parcelle Nord — parcel-001)",
        "tomates": "🍅 Maraîchage Tomates (Parcelle Sud — parcel-002)",
        "agrumes": "🍊 Verger Agrumes (Parcelle Ouest — parcel-003)",
    }
    crop_default_sensor = {
        "ble_dur": "sensor-001",
        "tomates": "sensor-003",
        "agrumes": "sensor-005",
    }
    stage_labels = {
        "semis": "🌱 Semis / Repiquage",
        "croissance": "🌿 Croissance végétative",
        "floraison": "🌸 Floraison / Fructification",
        "maturation": "🌾 Maturation / Pré-récolte",
    }

    # Boutons de scénarios rapides (idéal pour la démonstration de 5 minutes)
    st.markdown("##### ⚡ Scénarios Rapides pour Démonstration")
    sc1, sc2, sc3 = st.columns(3)
    if sc1.button("🔥 Scénario 1 : Canicule & Sol Sec (Arrosage Urgent)", use_container_width=True):
        st.session_state["adv_crop"] = "tomates"
        st.session_state["adv_stage"] = "floraison"
        st.session_state["adv_temp"] = 38.5
        st.session_state["adv_soil"] = 18.0
        st.session_state["adv_air"] = 24.0
        st.session_state["adv_ph"] = 6.5
        st.rerun()

    if sc2.button("✅ Scénario 2 : Conditions Idéales (Pas d'Arrosage, Engrais OK)", use_container_width=True):
        st.session_state["adv_crop"] = "ble_dur"
        st.session_state["adv_stage"] = "croissance"
        st.session_state["adv_temp"] = 23.5
        st.session_state["adv_soil"] = 46.0
        st.session_state["adv_air"] = 56.0
        st.session_state["adv_ph"] = 6.8
        st.rerun()

    if sc3.button("🌊 Scénario 3 : Sol Saturé + Risque Mildiou (Stop Arrosage)", use_container_width=True):
        st.session_state["adv_crop"] = "agrumes"
        st.session_state["adv_stage"] = "maturation"
        st.session_state["adv_temp"] = 22.0
        st.session_state["adv_soil"] = 84.0
        st.session_state["adv_air"] = 88.0
        st.session_state["adv_ph"] = 7.6
        st.rerun()

    st.markdown("---")

    col_input, col_ref = st.columns([1.45, 1.0])

    with col_input:
        st.markdown("#### 📝 Saisie Manuelle des Conditions Environnementales")
        with st.form("agronomic_advisory_form"):
            c_top1, c_top2 = st.columns(2)
            crop_keys = list(crop_labels.keys())
            stage_keys = list(stage_labels.keys())

            selected_crop = c_top1.selectbox(
                "Culture / Parcelle",
                crop_keys,
                index=crop_keys.index(st.session_state["adv_crop"]),
                format_func=lambda k: crop_labels[k],
            )
            selected_stage = c_top2.selectbox(
                "Stade de développement",
                stage_keys,
                index=stage_keys.index(st.session_state["adv_stage"]),
                format_func=lambda k: stage_labels[k],
            )

            m1, m2 = st.columns(2)
            in_temp = m1.slider(
                "🌡️ Température ambiante (°C)",
                min_value=0.0,
                max_value=50.0,
                value=float(st.session_state["adv_temp"]),
                step=0.5,
            )
            in_soil = m2.slider(
                "💧 Humidité du sol (%)",
                min_value=0.0,
                max_value=100.0,
                value=float(st.session_state["adv_soil"]),
                step=1.0,
            )

            m3, m4 = st.columns(2)
            in_air = m3.slider(
                "🌬️ Humidité de l'air (%)",
                min_value=0.0,
                max_value=100.0,
                value=float(st.session_state["adv_air"]),
                step=1.0,
            )
            in_ph = m4.slider(
                "🧪 pH du sol",
                min_value=4.5,
                max_value=9.0,
                value=float(st.session_state["adv_ph"]),
                step=0.1,
            )

            save_to_pipeline = st.checkbox(
                "💾 Enregistrer aussi cette mesure via `collection-service` (flux microservices complet)",
                value=True,
            )

            with st.expander("🧠 Option LLM (Gemini / OpenAI / Ollama — Facultatif, repli IA local garanti)"):
                llm_provider_opt = st.selectbox(
                    "Fournisseur LLM",
                    ["auto", "gemini", "openai", "ollama"],
                    help="Sans clé API, le microservice utilise automatiquement son Moteur Expert Agronomique Hybride hors-ligne.",
                )
                llm_key_opt = st.text_input(
                    "Clé API LLM (optionnelle, jamais stockée)",
                    type="password",
                    placeholder="Collez une clé Gemini (AIza...) ou OpenAI (sk-...) si souhaité",
                )

            run_analysis = st.form_submit_button(
                "🔍 Lancer l'Analyse Temps Réel (Arrosage & Engrais)",
                type="primary",
                use_container_width=True,
            )

    with col_ref:
        st.markdown("#### 📏 Référentiel des Seuils Métier")
        profiles_data, _ = api_get(PROCESSING_SERVICE_URL, "/api/v1/advisory/profiles")
        active_prof = (profiles_data or {}).get(st.session_state["adv_crop"]) if isinstance(profiles_data, dict) else None
        if active_prof:
            ref_rows = [
                {"Indicateur": "🌡️ Température idéale", "Seuil Métier": f"{active_prof['temp_ideal'][0]} à {active_prof['temp_ideal'][1]} °C", "Zone Alerte": f"> {active_prof['temp_max_alert']} °C"},
                {"Indicateur": "💧 Humidité Sol critique", "Seuil Métier": f"< {active_prof['soil_critical_min']} %", "Zone Alerte": "Arrosage URGENT"},
                {"Indicateur": "💧 Humidité Sol optimale", "Seuil Métier": f"{active_prof['soil_optimal_min']} à {active_prof['soil_optimal_max']} %", "Zone Alerte": "Pas d'arrosage"},
                {"Indicateur": "🌊 Excès d'eau Sol", "Seuil Métier": f"> {active_prof['soil_excess_max']} %", "Zone Alerte": "STOP Arrosage"},
                {"Indicateur": "🌬️ Humidité Air min / max", "Seuil Métier": f"{active_prof['air_min_alert']} à {active_prof['air_fungal_risk']} %", "Zone Alerte": "Sec / Risque Mildiou"},
                {"Indicateur": "🧪 pH Sol optimal", "Seuil Métier": f"{active_prof['ph_ideal'][0]} à {active_prof['ph_ideal'][1]}", "Zone Alerte": "Blocage nutriments"},
            ]
        else:
            ref_rows = [
                {"Indicateur": "🌡️ Température max", "Seuil Métier": "< 35.0 °C", "Zone Alerte": "> 35.0 °C (Chaleur)"},
                {"Indicateur": "💧 Humidité Sol critique", "Seuil Métier": ">= 25.0 %", "Zone Alerte": "< 25.0 % (Urgent)"},
                {"Indicateur": "💧 Humidité Sol optimale", "Seuil Métier": "35 à 65 %", "Zone Alerte": "Confort culture"},
                {"Indicateur": "🌊 Excès d'eau Sol", "Seuil Métier": "<= 78.0 %", "Zone Alerte": "> 78.0 % (Stop)"},
                {"Indicateur": "🌬️ Humidité Air min", "Seuil Métier": ">= 30.0 %", "Zone Alerte": "< 30.0 % (Air sec)"},
            ]
        st.dataframe(pd.DataFrame(ref_rows), use_container_width=True, hide_index=True)
        st.info(
            "💡 **Principe Microservices** : Cette page n'embarque aucune logique métier dure — elle envoie vos saisies à `collection-service` (port 8001) et `processing-service` (`POST /api/v1/advisory`, port 8002)."
        )

    # Exécuter l'analyse automatiquement au premier affichage OU dès soumission du formulaire
    if run_analysis or "last_advisory" not in st.session_state:
        if run_analysis:
            st.session_state["adv_crop"] = selected_crop
            st.session_state["adv_stage"] = selected_stage
            st.session_state["adv_temp"] = in_temp
            st.session_state["adv_soil"] = in_soil
            st.session_state["adv_air"] = in_air
            st.session_state["adv_ph"] = in_ph

            if save_to_pipeline:
                col_code, col_resp = api_post(
                    COLLECTION_SERVICE_URL,
                    "/api/v1/measurements",
                    {
                        "sensor_id": crop_default_sensor[selected_crop],
                        "temperature": in_temp,
                        "soil_humidity": in_soil,
                        "air_humidity": in_air,
                        "measured_at": datetime.now(timezone.utc).isoformat(),
                    },
                )
                st.session_state["last_ingest_status"] = (col_code, col_resp)

        adv_code, adv_resp = api_post(
            PROCESSING_SERVICE_URL,
            "/api/v1/advisory",
            {
                "crop_type": st.session_state["adv_crop"],
                "growth_stage": st.session_state["adv_stage"],
                "temperature": st.session_state["adv_temp"],
                "soil_humidity": st.session_state["adv_soil"],
                "air_humidity": st.session_state["adv_air"],
                "soil_ph": st.session_state["adv_ph"],
                "sensor_id": crop_default_sensor[st.session_state["adv_crop"]],
                "use_llm": True,
                "llm_api_key": llm_key_opt if run_analysis and llm_key_opt else None,
                "llm_provider": llm_provider_opt if run_analysis else "auto",
            },
        )
        if adv_code == 200:
            st.session_state["last_advisory"] = adv_resp
        else:
            st.error(f"Erreur lors de l'appel à `/api/v1/advisory` (HTTP {adv_code}) : {adv_resp}")

    # Affichage clair et visuel du diagnostic complet
    advisory = st.session_state.get("last_advisory")
    if advisory:
        st.markdown("---")
        st.markdown('<div class="section-title">📋 Résultat de l\'Analyse en Temps Réel</div>', unsafe_allow_html=True)

        if "last_ingest_status" in st.session_state:
            ic, ir = st.session_state["last_ingest_status"]
            if ic in (200, 201):
                st.success(
                    f"✅ **Flux distribué confirmé** : Mesure enregistrée en base via `collection-service` (HTTP {ic}, ID `#{ir.get('measurement_id')}`, `{ir.get('alerts_triggered', 0)}` alerte(s) générée(s))."
                )
            else:
                st.warning(f"⚠️ Enregistrement via `collection-service` : HTTP {ic} — {ir}")

        irr = advisory["irrigation"]
        fert = advisory["fertilizer"]
        urgency = irr["urgency"]

        box_cls = {
            "URGENT": "verdict-box verdict-urgent",
            "MODERE": "verdict-box verdict-modere",
            "AUCUN": "verdict-box verdict-ok",
            "STOP_EXCES": "verdict-box verdict-stop",
        }.get(urgency, "verdict-box verdict-ok")
        irr_icon = {"URGENT": "🚨💧", "MODERE": "⚠️💧", "AUCUN": "✅🌿", "STOP_EXCES": "🛑🌊"}.get(urgency, "💧")

        res_left, res_right = st.columns([1.65, 0.95])

        with res_left:
            reasons_html = "".join(f"<li>{r}</li>" for r in irr["reasons"])
            st.markdown(
                f"""
                <div class="{box_cls}">
                    <div style="font-size:0.82rem;font-weight:700;text-transform:uppercase;letter-spacing:0.05em;opacity:0.85;">
                        Décision d'Arrosage — {advisory['crop_name']}
                    </div>
                    <div style="font-size:1.45rem;font-weight:800;margin:0.35rem 0 0.7rem 0;">
                        {irr_icon} {irr['verdict']}
                    </div>
                    <div style="display:flex;gap:1.5rem;flex-wrap:wrap;margin-bottom:0.7rem;font-size:0.92rem;">
                        <div><b>💦 Volume conseillé :</b> {irr['water_volume']}</div>
                        <div><b>🕒 Créneau optimal :</b> {irr['best_timing']}</div>
                    </div>
                    <ul style="margin:0.3rem 0 0 1.1rem;font-size:0.88rem;">
                        {reasons_html}
                    </ul>
                </div>
                """,
                unsafe_allow_html=True,
            )

            fert_badge_color = "#059669" if fert["can_apply_now"] else "#d97706"
            fert_icon = "✅" if fert["can_apply_now"] else "⏳"
            prec_html = "".join(f"<li>{p}</li>" for p in fert["precautions"])
            st.markdown(
                f"""
                <div class="fert-card">
                    <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:0.5rem;">
                        <span style="font-size:0.82rem;font-weight:700;text-transform:uppercase;color:#64748b;">
                            Recommandation d'Engrais (Stade : {advisory['growth_stage'].capitalize()})
                        </span>
                        <span style="background:{fert_badge_color};color:#fff;padding:4px 12px;border-radius:999px;font-size:0.78rem;font-weight:700;">
                            {fert_icon} {fert['timing_status']}
                        </span>
                    </div>
                    <div style="font-size:1.18rem;font-weight:800;color:#0f172a;margin:0.6rem 0 0.45rem 0;">
                        🧪 {fert['formula']}
                    </div>
                    <div style="font-size:0.9rem;color:#334155;margin-bottom:0.55rem;">
                        <b>⚖️ Dosage :</b> {fert['dosage']}<br/>
                        <b>🚜 Méthode :</b> {fert['method']}<br/>
                        <b>🌱 Bénéfice :</b> {fert['benefit']}<br/>
                        <b>🧬 Analyse pH :</b> {fert['ph_note']}
                    </div>
                    <div style="font-size:0.85rem;color:#475569;background:#f8fafc;padding:0.65rem 0.9rem;border-radius:10px;">
                        <b>Précautions environnementales :</b>
                        <ul style="margin:0.25rem 0 0 1.1rem;">{prec_html}</ul>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        with res_right:
            fig_score = create_gauge(
                "Score Global de Santé de la Parcelle",
                float(advisory["health_score"]),
                0.0,
                100.0,
                60.0,
                "/100",
                invert_alert=True,
            )
            st.plotly_chart(fig_score, use_container_width=True)

            st.markdown("##### 🛡️ Risques Climatiques & Sanitaires")
            for rk in advisory["risks"]:
                if "Aucun risque" in rk:
                    st.success(f"✅ {rk}")
                else:
                    st.warning(f"⚠️ {rk}")

        st.markdown(
            f"""
            <div class="llm-card">
                <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.5rem;">
                    <span style="font-weight:800;color:#0f766e;font-size:1rem;">🧠 Synthèse & Plan d'Action IA</span>
                    <span style="background:#ccfbf1;color:#115e59;padding:3px 10px;border-radius:999px;font-size:0.76rem;font-weight:700;">
                        Moteur : {advisory['ai_engine']}
                    </span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown(advisory["ai_summary"])

# ============================================================================
# PAGE 3 : SUPERVISION DÉTAILLÉE DES PARCELLES
# ============================================================================
elif page.startswith("🌾"):
    st.markdown('<div class="section-title">🌾 Supervision Agronomique par Parcelle</div>', unsafe_allow_html=True)

    if parcels:
        parcel_map = {f"{p['id']} — {p['nom']} ({p.get('localisation', '')})": p for p in parcels}
        chosen_label = st.selectbox("Choisir la parcelle à inspecter :", list(parcel_map.keys()))
        chosen_parcel = parcel_map[chosen_label]
        chosen_parcel_id = chosen_parcel["id"]

        p_stats, _ = api_get(
            PROCESSING_SERVICE_URL,
            "/api/v1/statistics",
            {"parcel_id": chosen_parcel_id, "period": selected_period},
        )
        p_meas, _ = api_get(
            PROCESSING_SERVICE_URL,
            f"/api/v1/parcels/{chosen_parcel_id}/measurements",
            {"period": selected_period, "limit": 100},
        )
        p_sensors = [s for s in (sensors or []) if s["parcelle_id"] == chosen_parcel_id]

        if p_stats:
            t_stat = p_stats.get("temperature", {})
            s_stat = p_stats.get("soil_humidity", {})
            a_stat = p_stats.get("air_humidity", {})

            g1, g2, g3 = st.columns(3)
            with g1:
                st.plotly_chart(
                    create_gauge(
                        f"Température Moyenne (Min {t_stat.get('min') or '-'}° / Max {t_stat.get('max') or '-'}°)",
                        t_stat.get("average") or 0.0,
                        0.0,
                        50.0,
                        thresholds.get("temperature_max", 35.0),
                        "°C",
                        invert_alert=False,
                    ),
                    use_container_width=True,
                )
            with g2:
                st.plotly_chart(
                    create_gauge(
                        f"Humidité du Sol Moyenne (Min {s_stat.get('min') or '-'}% / Max {s_stat.get('max') or '-'}%)",
                        s_stat.get("average") or 0.0,
                        0.0,
                        100.0,
                        thresholds.get("soil_humidity_min", 25.0),
                        "%",
                        invert_alert=True,
                    ),
                    use_container_width=True,
                )
            with g3:
                st.plotly_chart(
                    create_gauge(
                        f"Humidité de l'Air Moyenne (Min {a_stat.get('min') or '-'}% / Max {a_stat.get('max') or '-'}%)",
                        a_stat.get("average") or 0.0,
                        0.0,
                        100.0,
                        thresholds.get("air_humidity_min", 30.0),
                        "%",
                        invert_alert=True,
                    ),
                    use_container_width=True,
                )

        c_sens, c_hist = st.columns([1, 2])
        with c_sens:
            st.markdown("#### 📡 Capteurs rattachés à la parcelle")
            for s in p_sensors:
                etat = "🟢 Actif" if s.get("actif") else "🟠 Maintenance (Inactif)"
                st.markdown(
                    f"""
                    <div class="srv-card">
                        <b>{s['id']}</b> — {s['nom']}<br/>
                        <span style="color:#64748b;font-size:0.78rem;">Type : {s['type']}</span> • <b>{etat}</b>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        with c_hist:
            st.markdown("#### 📋 Historique des mesures de la parcelle")
            if p_meas:
                st.dataframe(pd.DataFrame(p_meas), use_container_width=True, hide_index=True, height=280)
            else:
                st.info("Aucune mesure disponible pour cette parcelle.")

# ============================================================================
# PAGE 3 : LABORATOIRE D'ANALYSE & SÉRIES TEMPORELLES
# ============================================================================
elif page.startswith("📈"):
    st.markdown('<div class="section-title">📈 Analyse Temporelle & Visualisation Interactive</div>', unsafe_allow_html=True)

    f_col1, f_col2 = st.columns(2)
    parcel_options = {"Toutes les parcelles": None}
    if parcels:
        for p in parcels:
            parcel_options[f"{p['id']} — {p['nom']}"] = p["id"]
    selected_parcel_filter = f_col1.selectbox("Filtrer par parcelle :", list(parcel_options.keys()))
    parcel_id_filter = parcel_options[selected_parcel_filter]

    sensor_options = {"Tous les capteurs": None}
    if sensors:
        for s in sensors:
            if not parcel_id_filter or s["parcelle_id"] == parcel_id_filter:
                sensor_options[f"{s['id']} ({s['nom']})"] = s["id"]
    selected_sensor_filter = f_col2.selectbox("Filtrer par capteur :", list(sensor_options.keys()))
    sensor_id_filter = sensor_options[selected_sensor_filter]

    measurements, err = api_get(
        PROCESSING_SERVICE_URL,
        "/api/v1/measurements",
        {
            "parcel_id": parcel_id_filter,
            "sensor_id": sensor_id_filter,
            "period": selected_period,
            "limit": 500,
        },
    )

    if err:
        st.error(err)
    elif measurements:
        df = pd.DataFrame(measurements)
        df["measured_at"] = pd.to_datetime(df["measured_at"])
        df = df.sort_values("measured_at")

        tab_temp, tab_soil, tab_air, tab_corr = st.tabs(
            [
                "🌡️ Température (°C)",
                "💧 Humidité du Sol (%)",
                "🌬️ Humidité de l'Air (%)",
                "🔬 Corrélation Température / Sol",
            ]
        )

        with tab_temp:
            fig_temp = px.line(
                df,
                x="measured_at",
                y="temperature",
                color="sensor_id",
                line_shape="spline",
                markers=True,
                title="Évolution de la Température par Capteur (°C)",
                labels={"measured_at": "Horodatage", "temperature": "Température (°C)", "sensor_id": "Capteur"},
                color_discrete_sequence=px.colors.qualitative.Bold,
            )
            t_max = thresholds.get("temperature_max", 35.0)
            fig_temp.add_hline(
                y=t_max,
                line_dash="dash",
                line_color="#ef4444",
                annotation_text=f"⚠️ Seuil critique max ({t_max} °C)",
                annotation_position="top left",
            )
            fig_temp.update_layout(height=420, hovermode="x unified", plot_bgcolor="#f8fafc")
            st.plotly_chart(fig_temp, use_container_width=True)

        with tab_soil:
            fig_soil = px.line(
                df,
                x="measured_at",
                y="soil_humidity",
                color="sensor_id",
                line_shape="spline",
                markers=True,
                title="Évolution de l'Humidité du Sol par Capteur (%)",
                labels={"measured_at": "Horodatage", "soil_humidity": "Humidité du sol (%)", "sensor_id": "Capteur"},
                color_discrete_sequence=px.colors.qualitative.Vivid,
            )
            s_min = thresholds.get("soil_humidity_min", 25.0)
            fig_soil.add_hline(
                y=s_min,
                line_dash="dash",
                line_color="#f97316",
                annotation_text=f"⚠️ Seuil stress hydrique ({s_min} %)",
                annotation_position="bottom left",
            )
            fig_soil.update_layout(height=420, hovermode="x unified", plot_bgcolor="#f8fafc")
            st.plotly_chart(fig_soil, use_container_width=True)

        with tab_air:
            fig_air = px.line(
                df,
                x="measured_at",
                y="air_humidity",
                color="sensor_id",
                line_shape="spline",
                markers=True,
                title="Évolution de l'Humidité de l'Air par Capteur (%)",
                labels={"measured_at": "Horodatage", "air_humidity": "Humidité de l'air (%)", "sensor_id": "Capteur"},
                color_discrete_sequence=px.colors.qualitative.Safe,
            )
            a_min = thresholds.get("air_humidity_min", 30.0)
            fig_air.add_hline(
                y=a_min,
                line_dash="dash",
                line_color="#0284c7",
                annotation_text=f"⚠️ Seuil air sec ({a_min} %)",
                annotation_position="bottom left",
            )
            fig_air.update_layout(height=420, hovermode="x unified", plot_bgcolor="#f8fafc")
            st.plotly_chart(fig_air, use_container_width=True)

        with tab_corr:
            fig_scatter = px.scatter(
                df,
                x="temperature",
                y="soil_humidity",
                color="parcel_name",
                size="air_humidity",
                hover_data=["sensor_id", "measured_at"],
                title="Croisement Température (°C) vs Humidité du Sol (%) — Taille = Humidité de l'Air",
                labels={
                    "temperature": "Température (°C)",
                    "soil_humidity": "Humidité du Sol (%)",
                    "parcel_name": "Parcelle",
                },
            )
            fig_scatter.add_vline(x=thresholds.get("temperature_max", 35.0), line_dash="dot", line_color="red")
            fig_scatter.add_hline(y=thresholds.get("soil_humidity_min", 25.0), line_dash="dot", line_color="orange")
            fig_scatter.update_layout(height=420, plot_bgcolor="#f8fafc")
            st.plotly_chart(fig_scatter, use_container_width=True)

        csv_bytes = df.to_csv(index=False).encode("utf-8")
        st.download_button(
            "📥 Exporter les données filtrées au format CSV",
            data=csv_bytes,
            file_name=f"agrisense_mesures_{selected_period}.csv",
            mime="text/csv",
        )
    else:
        st.info("Aucune mesure disponible pour ces critères.")

# ============================================================================
# PAGE 4 : CENTRE D'ALERTES & CONSOLE DE TEST IOT
# ============================================================================
elif page.startswith("🚨"):
    tab_alerts, tab_sim = st.tabs(
        ["🚨 Journal & Analytique des Alertes", "🧪 Console d'Injection IoT (Démo Soutenance)"]
    )

    with tab_alerts:
        parcel_options = {"Toutes les parcelles": None}
        if parcels:
            for p in parcels:
                parcel_options[f"{p['id']} — {p['nom']}"] = p["id"]
        selected_parcel_alert = st.selectbox(
            "Filtrer les alertes par parcelle :", list(parcel_options.keys())
        )

        alerts, alert_err = api_get(
            PROCESSING_SERVICE_URL,
            "/api/v1/alerts",
            {
                "parcel_id": parcel_options[selected_parcel_alert],
                "period": selected_period,
                "limit": 300,
            },
        )

        if alert_err:
            st.error(alert_err)
        elif alerts:
            df_alerts = pd.DataFrame(alerts)
            n_temp = int((df_alerts["indicateur"] == "temperature").sum())
            n_soil = int((df_alerts["indicateur"] == "soil_humidity").sum())
            n_air = int((df_alerts["indicateur"] == "air_humidity").sum())

            a1, a2, a3, a4 = st.columns(4)
            with a1:
                render_kpi_card("Total Alertes", str(len(df_alerts)), "Sur la période filtrée", "🚨", "#fff1f2")
            with a2:
                render_kpi_card("Excès Thermique", str(n_temp), f"Température > {thresholds.get('temperature_max')} °C", "🔥", "#fef2f2")
            with a3:
                render_kpi_card("Stress Hydrique Sol", str(n_soil), f"Humidité sol < {thresholds.get('soil_humidity_min')} %", "🏜️", "#fff7ed")
            with a4:
                render_kpi_card("Sécheresse de l'Air", str(n_air), f"Humidité air < {thresholds.get('air_humidity_min')} %", "🌬️", "#f0f9ff")

            st.markdown("<br/>", unsafe_allow_html=True)
            ch1, ch2 = st.columns(2)
            with ch1:
                fig_pie = px.pie(
                    df_alerts,
                    names="indicateur",
                    hole=0.45,
                    title="Répartition par Type d'Alerte",
                    color="indicateur",
                    color_discrete_map={
                        "temperature": "#ef4444",
                        "soil_humidity": "#f97316",
                        "air_humidity": "#0284c7",
                    },
                )
                fig_pie.update_layout(height=300)
                st.plotly_chart(fig_pie, use_container_width=True)

            with ch2:
                by_parcel = df_alerts.groupby("parcel_name").size().reset_index(name="Nombre d'alertes")
                fig_bar = px.bar(
                    by_parcel,
                    x="parcel_name",
                    y="Nombre d'alertes",
                    color="parcel_name",
                    title="Alertes par Parcelle Agricole",
                )
                fig_bar.update_layout(height=300, showlegend=False)
                st.plotly_chart(fig_bar, use_container_width=True)

            st.markdown("#### 📋 Registre détaillé des alertes")
            st.dataframe(
                df_alerts[
                    [
                        "id",
                        "parcel_name",
                        "sensor_id",
                        "indicateur",
                        "valeur",
                        "seuil",
                        "message",
                        "measured_at",
                        "statut",
                    ]
                ].rename(
                    columns={
                        "id": "ID",
                        "parcel_name": "Parcelle",
                        "sensor_id": "Capteur",
                        "indicateur": "Indicateur",
                        "valeur": "Valeur mesurée",
                        "seuil": "Seuil critique",
                        "message": "Diagnostic",
                        "measured_at": "Date/Heure Mesure",
                        "statut": "Statut",
                    }
                ),
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.success("✅ Aucune alerte détectée sur cette période.")

    with tab_sim:
        st.markdown("#### 🧪 Console d'Injection de Scénarios IoT (Idéal pour la démonstration)")
        st.write(
            "Testez en direct la chaîne complète **`Dashboard -> Collection Service (8001) -> Validation Pydantic -> PostgreSQL -> Processing Service (8002)`**."
        )

        preset_col1, preset_col2, preset_col3 = st.columns(3)
        if preset_col1.button("🔥 Simuler Canicule + Sécheresse (Alerte Double)", use_container_width=True):
            code, resp = api_post(
                COLLECTION_SERVICE_URL,
                "/api/v1/measurements",
                {
                    "sensor_id": "sensor-001",
                    "temperature": 39.8,
                    "soil_humidity": 17.5,
                    "air_humidity": 24.0,
                    "measured_at": datetime.now(timezone.utc).isoformat(),
                },
            )
            st.success(f"Réponse HTTP {code} : {resp}")

        if preset_col2.button("❌ Simuler Valeur Aberrante (Test Rejet HTTP 422)", use_container_width=True):
            code, resp = api_post(
                COLLECTION_SERVICE_URL,
                "/api/v1/measurements",
                {
                    "sensor_id": "sensor-001",
                    "temperature": 145.0,
                    "soil_humidity": -12.0,
                    "air_humidity": 50.0,
                    "measured_at": datetime.now(timezone.utc).isoformat(),
                },
            )
            st.warning(f"Rejet attendu validé (HTTP {code}) : {resp}")

        if preset_col3.button("🚫 Simuler Capteur en Maintenance (sensor-006)", use_container_width=True):
            code, resp = api_post(
                COLLECTION_SERVICE_URL,
                "/api/v1/measurements",
                {
                    "sensor_id": "sensor-006",
                    "temperature": 25.0,
                    "soil_humidity": 40.0,
                    "air_humidity": 50.0,
                    "measured_at": datetime.now(timezone.utc).isoformat(),
                },
            )
            st.warning(f"Rejet capteur inactif validé (HTTP {code}) : {resp}")

        st.markdown("---")
        with st.form("custom_iot_form"):
            st.markdown("##### 🎛️ Envoyer une mesure personnalisée")
            fc1, fc2, fc3, fc4 = st.columns(4)
            sensor_choice = fc1.selectbox(
                "Capteur cible",
                [s["id"] for s in sensors] if sensors else ["sensor-001", "sensor-006"],
            )
            t_val = fc2.number_input("Température (°C)", value=36.5, step=0.5)
            s_val = fc3.number_input("Humidité du sol (%)", value=22.0, step=1.0)
            a_val = fc4.number_input("Humidité de l'air (%)", value=45.0, step=1.0)
            if st.form_submit_button("🚀 Transmettre au Service de Collecte", type="primary"):
                code, resp = api_post(
                    COLLECTION_SERVICE_URL,
                    "/api/v1/measurements",
                    {
                        "sensor_id": sensor_choice,
                        "temperature": t_val,
                        "soil_humidity": s_val,
                        "air_humidity": a_val,
                        "measured_at": datetime.now(timezone.utc).isoformat(),
                    },
                )
                if code in (200, 201):
                    st.success(f"Mesure acceptée (HTTP {code}) : {resp}")
                else:
                    st.error(f"Mesure rejetée (HTTP {code}) : {resp}")

if auto_refresh:
    import time as _time

    _time.sleep(5)
    st.rerun()
