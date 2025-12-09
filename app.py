import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import io

# ✅ Configuration de la page
st.set_page_config(
    page_title="MonitorSSH",
    page_icon="🔒",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 🖤 CSS terminal SSH
st.markdown("""
<style>
    .main { background-color: #0d0d0d !important; color: #00ff41; }
    .stApp { background-color: #0d0d0d !important; }
    h1, h2, h3 { color: #33ff77 !important; text-shadow: 0 0 5px #00ff41; }
    .stMetric { background-color: #1a1a1a; border-radius: 8px; padding: 15px; }
    .stMetric > div { color: #ffffff !important; font-weight: bold; }
    .stSidebar { background-color: #141414 !important; }
    .stSidebar .stSelectbox, .stSidebar .stMultiselect { color: #00ff41 !important; }
    .stDataFrame { background-color: #1a1a1a; }
    div[data-testid="stExpander"] { background-color: #1a1a1a; border: 1px solid #00ff41; }
    .stButton > button {
        background-color: #003311;
        color: #00ff41;
        border: 1px solid #00ff41;
        border-radius: 6px;
        font-weight: bold;
    }
    .stButton > button:hover {
        background-color: #005522;
        box-shadow: 0 0 8px #00ff41;
    }
</style>
""", unsafe_allow_html=True)

# ✅ Chargement des données
@st.cache_data
def load_data():
    df = pd.read_csv("dataset_ssh.csv")
    df["Timestamp"] = pd.to_datetime(df["Timestamp"], errors="coerce")
    return df

df = load_data()

if df.empty:
    st.error("🚨 Fichier dataset_ssh.csv vide.")
    st.stop()

# ✅ Sidebar — Filtres
st.sidebar.title("🔍 Filtres")
event_options = ["Tous"] + sorted(df["EventId"].dropna().unique())
selected_event = st.sidebar.selectbox("Type d'événement", event_options)
selected_ips = st.sidebar.multiselect("IPs", sorted(df["SourceIP"].dropna().unique()), default=[])

# ✅ Filtrage
df_filtered = df.copy()
if selected_event != "Tous":
    df_filtered = df_filtered[df_filtered["EventId"] == selected_event]
if selected_ips:
    df_filtered = df_filtered[df_filtered["SourceIP"].isin(selected_ips)]

if df_filtered.empty:
    st.warning("⚠️ Aucun résultat.")
    st.stop()

# ✅ Titre
st.title("🔒 MonitorSSH — Dashboard de surveillance SSH")
st.markdown("> *« Ce n’est pas une intrusion… c’est une tentative d’intrusion. »*")

# ✅ Métriques
col1, col2, col3, col4 = st.columns(4)
metrics = [
    ("événements", f"{len(df_filtered):,}"),
    ("Adresses IP", f"{df_filtered['SourceIP'].nunique()}"),
    ("utilisateurs", f"{df_filtered['User'].nunique()}"),
    ("période", f"{df_filtered['Timestamp'].min().date()} → {df_filtered['Timestamp'].max().date()}")
]
for i, (label, value) in enumerate(metrics):
    with [col1, col2, col3, col4][i]:
        st.markdown(f"""
        <div style="background-color: #1a1a1a; padding: 15px; border-radius: 8px; text-align: center;">
            <p style="color: #00ff41; font-size: 16px; margin: 0;">{label}</p>
            <h3 style="color: #ffffff; margin: 5px 0;">{value}</h3>
        </div>
        """, unsafe_allow_html=True)

# ✅ Graphiques rapides
colA, colB = st.columns(2)
with colA:
    st.subheader("🌐 Top 5 IPs")
    st.bar_chart(df_filtered["SourceIP"].value_counts().head(5), color="#00ff41")
with colB:
    st.subheader("👤 Top 5 users")
    st.bar_chart(df_filtered["User"].value_counts().head(5), color="#ffaa00")

# ✅ Évolution temporelle
st.subheader("📈 Évolution")
if not df_filtered["Timestamp"].isna().all():
    df_filtered["Date"] = df_filtered["Timestamp"].dt.date
    st.line_chart(df_filtered.groupby("Date").size(), color="#ff3366")
else:
    st.info("📆 Pas de dates valides.")

# ✅ 🧀 FROMAGE JAUGE — version principale (largeur réduite)
st.subheader("🧀 Répartition des événements (jauge fromagère)")

event_counts = df_filtered["EventId"].value_counts().head(6)
if not event_counts.empty:
    # 🔽 Changement ici : figsize=(6, 4) au lieu de (8, 4)
    fig, ax = plt.subplots(figsize=(6, 4), facecolor="#0d0d0d")
    ax.set_facecolor("#0d0d0d")

    theta = np.linspace(0, np.pi, 100)
    ax.plot(0.5 + 0.4 * np.cos(theta), 0.5 + 0.4 * np.sin(theta), color="#666", lw=10, alpha=0.3)

    colors = ["#ff3333", "#ffff00", "#00ff41", "#00cc55", "#5588ff", "#ffaa00"]
    for i, (event_id, count) in enumerate(event_counts.items()):
        start = np.pi * (i / len(event_counts))
        end = np.pi * ((i + 1) / len(event_counts))
        theta_fill = np.linspace(start, end, 30)
        x = np.concatenate([[0.5], 0.5 + 0.4 * np.cos(theta_fill), [0.5]])
        y = np.concatenate([[0.5], 0.5 + 0.4 * np.sin(theta_fill), [0.5]])
        ax.fill(x, y, color=colors[i % len(colors)], alpha=0.8, edgecolor="#00ff41", linewidth=1)

    max_idx = 0
    angle_needle = np.pi * (max_idx + 0.5) / len(event_counts)
    ax.plot([0.5, 0.5 + 0.35 * np.cos(angle_needle)],
            [0.5, 0.5 + 0.35 * np.sin(angle_needle)],
            color="white", lw=3, marker='o', markersize=6)

    for i, (event_id, count) in enumerate(event_counts.items()):
        angle = np.pi * (i + 0.5) / len(event_counts)
        x = 0.5 + 0.48 * np.cos(angle)
        y = 0.5 + 0.48 * np.sin(angle)
        ax.text(x, y, f"{event_id}\n({count})", color="#00ff41", ha="center", va="center", fontsize=10)

    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    ax.set_title("Top EventIds — Fromage Data", color="#33ff77", fontsize=14)
    st.pyplot(fig, use_container_width=True)
else:
    st.info("📊 Aucun EventId à afficher.")

# ✅ 🔍 Bouton "Agrandir le fromage" (aussi réduit en largeur)
if st.button("🔍 Agrandir le fromage"):
    # 🔽 Changement ici : figsize=(10, 6) au lieu de (12, 6)
    fig_big, ax_big = plt.subplots(figsize=(10, 6), facecolor="#0d0d0d")
    ax_big.set_facecolor("#0d0d0d")
    
    if not event_counts.empty:
        theta = np.linspace(0, np.pi, 100)
        ax_big.plot(0.5 + 0.45 * np.cos(theta), 0.5 + 0.45 * np.sin(theta), color="#666", lw=12, alpha=0.4)

        colors = ["#ff3333", "#ffff00", "#00ff41", "#00cc55", "#5588ff", "#ffaa00"]
        for i, (event_id, count) in enumerate(event_counts.items()):
            start = np.pi * (i / len(event_counts))
            end = np.pi * ((i + 1) / len(event_counts))
            theta_fill = np.linspace(start, end, 30)
            x = np.concatenate([[0.5], 0.5 + 0.45 * np.cos(theta_fill), [0.5]])
            y = np.concatenate([[0.5], 0.5 + 0.45 * np.sin(theta_fill), [0.5]])
            ax_big.fill(x, y, color=colors[i % len(colors)], alpha=0.85, edgecolor="#00ff41", linewidth=2)

        max_idx = 0
        angle_needle = np.pi * (max_idx + 0.5) / len(event_counts)
        ax_big.plot([0.5, 0.5 + 0.42 * np.cos(angle_needle)],
                    [0.5, 0.5 + 0.42 * np.sin(angle_needle)],
                    color="white", lw=4, marker='o', markersize=8)

        for i, (event_id, count) in enumerate(event_counts.items()):
            angle = np.pi * (i + 0.5) / len(event_counts)
            x = 0.5 + 0.53 * np.cos(angle)
            y = 0.5 + 0.53 * np.sin(angle)
            ax_big.text(x, y, f"{event_id}\n({count})", color="#00ff41", ha="center", va="center", fontsize=14, weight="bold")

        ax_big.set_xlim(0, 1)
        ax_big.set_ylim(0, 1)
        ax_big.axis("off")
        ax_big.set_title("🧀 Fromage Jauge — Vue agrandie", color="#33ff77", fontsize=20, pad=20)
        st.pyplot(fig_big, use_container_width=True)

# ✅ Heatmap pays
st.subheader("🌍 Origine des attaques")
def get_country(ip):
    ip = str(ip)
    if ip.startswith(("192.168", "10.", "172.16")): return "LAN"
    if ip.startswith(("213.", "82.", "90.", "194.")): return "FR"
    if ip.startswith(("69.", "73.", "173.", "104.", "3.", "52.", "54.")): return "US"
    if ip.startswith(("185.", "91.", "5.", "45.")): return "RU"
    if ip.startswith(("222.", "114.", "27.")): return "CN"
    if ip.startswith(("177.", "189.", "200.")): return "BR"
    if ip.startswith(("77.", "141.")): return "DE"
    return "??"

country_labels = {"FR": "🇫🇷 France", "US": "🇺🇸 US", "RU": "🇷🇺 RU", "CN": "🇨🇳 CN", "BR": "🇧🇷 BR", "DE": "🇩🇪 DE", "LAN": "🏠 LAN", "??": "❓ ??"}
df_filtered["CC"] = df_filtered["SourceIP"].apply(get_country)
counts = df_filtered["CC"].value_counts()
for code, total in counts.items():
    label = country_labels.get(code, f"❓ {code}")
    bar = "█" * min(30, int(total / (counts.max() or 1) * 30))
    st.markdown(f"`{label:<14} | {bar:<30} | {total}`", unsafe_allow_html=True)

# ✅ Données & Export
st.subheader("📋 Événements")
st.dataframe(df_filtered[["Timestamp", "EventId", "SourceIP", "User", "Raw_Message"]].sort_values("Timestamp", ascending=False), use_container_width=True, height=300)

st.subheader("📤 Export")
csv = df_filtered.to_csv(index=False).encode("utf-8")
st.download_button("⬇️ Télécharger CSV", csv, "monitorssh_filtered.csv", "text/csv")

# ✅ Footer
st.markdown("<hr style='border:1px solid #00ff41'>", unsafe_allow_html=True)
