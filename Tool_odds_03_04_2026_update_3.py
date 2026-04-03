import streamlit as st
import requests
import pandas as pd
import time
from streamlit_autorefresh import st_autorefresh

# ================= CONFIG =================
SPORT_ID = 1

BASE_URLS = [
    "https://1xlite-24536.bar",
    "https://1xfun888bet.com",
    "https://1xlite-243523.top",
    "https://1xlite-305683.top"
]

HEADERS = {
    "User-Agent": "Mozilla/5.0",
    "Accept-Encoding": "identity"
}

st.set_page_config(page_title="TOOL_ODDS_FULL_BLACK_MR90", layout="wide")
st.title("⚽ TOOL ODDS FULL_BLACK MR90")

# ================= AUTO REFRESH =================
st_autorefresh(interval=10000, key="datarefresh")  # 10s cho ổn định

# ================= API =================
def get_match_list():
    for base in BASE_URLS:
        try:
            url = f"{base}/service-api/LiveFeed/Get1x2_VZip?sports={SPORT_ID}&count=30&lng=vi&gr=819&mode=4&country=43&virtualSports=true&noFilterBlockEvent=true"
            res = requests.get(url, headers=HEADERS, timeout=10)
            data = res.json()

            if data.get("Value"):
                return data.get("Value")

        except:
            continue

    return []

def get_match_detail(match_id):
    for base in BASE_URLS:
        try:
            url = f"{base}/service-api/LiveFeed/GetGameZip?id={match_id}&lng=vi"
            res = requests.get(url, headers=HEADERS, timeout=10)
            data = res.json()

            if data.get("Value"):
                return data.get("Value")

        except:
            continue

    return {}

# ================= FETCH =================
def fetch_football():
    rows = []
    matches = get_match_list()

    for m in matches:
        match_id = m.get("I")
        data = get_match_detail(match_id)

        if not data:
            continue

        league = data.get("LE", "")
        match_name = f"{data.get('O1')} vs {data.get('O2')}"

        sc = data.get("SC", {})
        minute = int(sc.get("TS", 0)) // 60

        score1 = sc.get("FS", {}).get("S1", 0)
        score2 = sc.get("FS", {}).get("S2", 0)
        score = f"{score1}-{score2}"

        markets = data.get("E", [])
        seen = set()

        for e in markets:
            g = e.get("G")
            t = e.get("T")
            line = e.get("P", 0)
            odd = e.get("C")

            if not (odd and 1.015 <= odd <= 1.02):
                continue

            if line is None or line <= 0:
                continue

            key = (match_name, line, odd)
            if key in seen:
                continue

            # TEAM TOTAL
            if g == 62:
                team = "T1" if t in [13, 9] else "T2"

                rows.append({
                    "League": league,
                    "Match": match_name,
                    "Score": score,
                    "Bet": f"U{line} (TEAM {team})",
                    "Odds": odd,
                    "Half": "FT",
                    "Minute": minute
                })

                seen.add(key)
                continue

            # TOTAL
            if g == 15 and t == 12:
                rows.append({
                    "League": league,
                    "Match": match_name,
                    "Score": score,
                    "Bet": f"U{line} (TOTAL)",
                    "Odds": odd,
                    "Half": "FT",
                    "Minute": minute
                })

                seen.add(key)
                continue

    return rows

# ================= DATA =================
@st.cache_data(ttl=10)
def get_data():
    return pd.DataFrame(fetch_football())

# ================= LOAD DATA (FIX QUAY) =================
if "data" not in st.session_state:
    with st.spinner("Đang load dữ liệu lần đầu..."):
        st.session_state.data = get_data()
else:
    # refresh nhẹ (không spinner)
    st.session_state.data = get_data()

df = st.session_state.data
current_time = time.strftime('%H:%M:%S')

# ================= UI =================
col1, col2 = st.columns(2)
col1.metric("📊 Total Kèo", len(df))
col2.metric("⏱ Time", current_time)

if not df.empty:

    display_df = df[[
        "League",
        "Match",
        "Score",
        "Bet",
        "Odds",
        "Half",
        "Minute"
    ]]

    def highlight(row):
        if row["Odds"] == 1.016:
            return ["background-color: #00FF00; color: black;"] * len(row)

        if row["Odds"] == 1.015:
            return ["background-color: yellow; color: black; font-weight: bold;"] * len(row)

        return [""] * len(row)

    styled_df = display_df.style.apply(highlight, axis=1)

    st.dataframe(styled_df, use_container_width=True)

else:
    st.warning("⚠️ Không có kèo hoặc API bị chặn")