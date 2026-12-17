import html
import random
from datetime import datetime
from zoneinfo import ZoneInfo

import pandas as pd
import streamlit as st
from streamlit_gsheets import GSheetsConnection

st.set_page_config(page_title="🎄 Christmas Movie Picker", page_icon="🎅", layout="wide")

PLATFORMS = ["Netflix", "Hulu", "Disney+", "Max", "Prime Video", "Peacock", "Apple TV", "Home Library", "Hallmark", "Other"]
REQUIRED_COLUMNS = ["Title", "Platform", "Watched", "Date Watched"]
TIMEZONE = ZoneInfo("America/New_York")  # so "today" is right even if the server runs in UTC


# ==========================================
# FESTIVE STYLING (snow, twinkling lights, theme)
# ==========================================
def festive_css():
    rng = random.Random(42)

    # Falling snow
    flakes = []
    for _ in range(45):
        left = rng.uniform(0, 100)
        size = rng.uniform(4, 11)
        dur = rng.uniform(9, 20)
        delay = -rng.uniform(0, 20)
        drift = rng.uniform(-40, 40)
        opacity = rng.uniform(0.4, 0.95)
        flakes.append(
            f'<i class="flake" style="left:{left:.1f}vw;width:{size:.1f}px;height:{size:.1f}px;'
            f"opacity:{opacity:.2f};animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s;"
            f'--drift:{drift:.0f}px"></i>'
        )

    # String of lights
    colors = ["#ff3b3b", "#ffd23f", "#3bd16f", "#3b9eff", "#ff7bd5"]
    bulbs = []
    for i in range(40):
        c = colors[i % len(colors)]
        delay = rng.uniform(0, 2)
        dur = rng.uniform(1.2, 2.6)
        bulbs.append(
            f'<b style="--c:{c};animation-duration:{dur:.2f}s;animation-delay:-{delay:.2f}s;'
            f'margin-top:{6 if i % 2 else 0}px"></b>'
        )

    css = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Mountains+of+Christmas:wght@400;700&family=Quicksand:wght@400;600&display=swap');

.stApp {
    background: radial-gradient(ellipse at top, #14502f 0%, #0b2e1a 55%, #061a0f 100%);
    background-attachment: fixed;
}
html, body, [class*="st-"], .stMarkdown, p, label { font-family: 'Quicksand', sans-serif; }
h1, h2, h3, .xmas-title { font-family: 'Mountains of Christmas', cursive !important; letter-spacing: .5px; }
h1 { font-size: 3.4rem !important; color: #fff8e7; text-shadow: 0 0 18px rgba(255, 210, 63, .45); }
h3 { color: #ffd23f; }

/* Force light text so it never depends on config.toml or the device's light/dark setting */
.stApp { color-scheme: dark; color: #fff8e7; }
.stMarkdown, .stMarkdown p, .stMarkdown li, .stMarkdown span,
[data-testid="stWidgetLabel"], [data-testid="stWidgetLabel"] *,
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] *,
[data-testid="stRadio"] label, [data-testid="stRadio"] label *,
[data-testid="stCheckbox"] label, [data-testid="stCheckbox"] label *,
button[data-baseweb="tab"], button[data-baseweb="tab"] *,
[data-testid="stTab"], [data-testid="stTab"] * { color: #fff8e7 !important; }
button[data-baseweb="tab"][aria-selected="true"], button[data-baseweb="tab"][aria-selected="true"] *,
[data-testid="stTab"][aria-selected="true"], [data-testid="stTab"][aria-selected="true"] * { color: #ffd23f !important; }
h1, h2 { color: #fff8e7 !important; }
h3 { color: #ffd23f !important; }
[data-testid="stCaptionContainer"] { opacity: .85; }
.stButton > button, [data-testid^="stBaseButton"] { color: #fff8e7; background-color: #0f3d24; }
.stButton > button[kind="primary"], [data-testid="stBaseButton-primary"] { background: linear-gradient(180deg, #e63946, #b3202c); }
.stButton > button:disabled { opacity: .45; }
.block-container { padding-top: 4.2rem !important; }
header[data-testid="stHeader"] { background: transparent; }

/* Buttons */
.stButton > button { border-radius: 999px; border: 2px solid #ffd23f; font-weight: 600; }
.stButton > button[kind="primary"] {
    background: linear-gradient(180deg, #e63946, #b3202c);
    box-shadow: 0 0 14px rgba(230, 57, 70, .6);
}
.stButton > button:hover { border-color: #fff; transform: translateY(-1px); }

/* Tabs */
button[data-baseweb="tab"] { font-size: 1.05rem; }

/* Falling snow */
.flake {
    position: fixed; top: -20px; z-index: 999990; pointer-events: none;
    background: #fff; border-radius: 50%; filter: blur(.5px);
    animation: fall linear infinite;
}
@keyframes fall {
    0%   { transform: translate3d(0, -5vh, 0); }
    50%  { transform: translate3d(var(--drift), 55vh, 0); }
    100% { transform: translate3d(calc(var(--drift) * -1), 108vh, 0); }
}

/* Twinkling lights */
.lights {
    position: fixed; top: 0; left: 0; right: 0; height: 34px; z-index: 999991;
    display: flex; justify-content: space-around; pointer-events: none;
}
.lights::before {
    content: ""; position: absolute; top: 4px; left: 0; right: 0; height: 2px;
    background: #0a1f12; box-shadow: 0 0 0 1px rgba(255, 255, 255, .08);
}
.lights b {
    position: relative; width: 11px; height: 16px; background: var(--c);
    border-radius: 50% 50% 50% 50% / 60% 60% 40% 40%; margin-top: 4px;
    box-shadow: 0 0 12px 3px var(--c); animation: twinkle ease-in-out infinite;
}
.lights b::before {
    content: ""; position: absolute; top: -4px; left: 2px; width: 7px; height: 5px;
    background: #2b2b2b; border-radius: 2px;
}
@keyframes twinkle {
    0%, 100% { opacity: 1; filter: brightness(1.3); }
    50%      { opacity: .25; filter: brightness(.6); box-shadow: 0 0 3px 0 var(--c); }
}

/* Tree */
.tree-wrap { text-align: center; }
.tree-box { position: relative; width: 100%; max-width: 340px; margin: 0 auto; }
.tree-box svg { width: 100%; height: auto; display: block; }
.tree-caption { color: #fff8e7; font-size: 1.1rem; font-weight: 600; margin-top: .25rem; }
.star-glow { animation: starpulse 2.4s ease-in-out infinite; transform-origin: 150px 28px; }
@keyframes starpulse { 0%, 100% { opacity: 1; } 50% { opacity: .8; } }

/* Ornaments: hover (desktop) or tap (phone) to see the movie */
.orn {
    position: absolute; width: 5.2%; aspect-ratio: 1; transform: translate(-50%, -50%);
    border-radius: 50%; cursor: pointer; outline: none;
    background: radial-gradient(circle at 32% 30%, #fff 0 9%, var(--c) 10% 100%);
    box-shadow: 0 0 6px 1px var(--c); animation: ornglow 3s ease-in-out infinite;
}
.orn::before {
    content: ""; position: absolute; left: 50%; top: -22%; width: 30%; height: 26%;
    transform: translateX(-50%); background: #d4af37; border-radius: 1px;
}
.orn::after {
    content: attr(data-tip); position: absolute; left: 50%; bottom: 150%; transform: translateX(-50%);
    width: max-content; max-width: 170px; padding: 6px 10px; border-radius: 8px;
    background: #fff8e7; color: #0b2e1a; font-size: .8rem; font-weight: 600; line-height: 1.25;
    white-space: pre-line; text-align: center; box-shadow: 0 2px 10px rgba(0, 0, 0, .5);
    opacity: 0; visibility: hidden; pointer-events: none; transition: opacity .15s;
}
.orn:hover, .orn:focus { z-index: 50; animation: none; box-shadow: 0 0 12px 4px #fff; }
.orn:hover::after, .orn:focus::after { opacity: 1; visibility: visible; }
@keyframes ornglow { 0%, 100% { filter: brightness(1); } 50% { filter: brightness(1.3); } }
</style>
"""
    css += '<div class="lights">' + "".join(bulbs) + "</div>"
    css += "".join(flakes)
    st.markdown(css, unsafe_allow_html=True)


# ==========================================
# TREE (one ornament per watched movie, star always lit)
# ==========================================
ORNAMENT_COLORS = ["#e63946", "#ffd23f", "#3b9eff", "#c0c7d1", "#b565e8", "#ff7bd5", "#ff9f1c", "#2ec4b6"]


def _tree_slots():
    """Fixed ornament positions inside the tree, shuffled so it fills in evenly."""
    slots = []
    for r in range(9):
        y = 88 + r * 22
        half = 0.62 * (y - 50) / 220 * 125
        n = r + 1
        spacing = 2 * half / n
        for i in range(n):
            x = 150 + ((i + 0.5) - n / 2) * spacing
            slots.append((x, y + (5 if i % 2 else 0)))
    random.Random(7).shuffle(slots)
    return slots


def fmt_date(value):
    d = pd.to_datetime(value, errors="coerce")
    return "" if pd.isna(d) else f"{d:%b} {d.day}, {d.year}"


def tree_html(watched_rows):
    """watched_rows: DataFrame of watched movies. One hoverable/tappable ornament each."""
    slots = _tree_slots()
    shown = min(len(watched_rows), len(slots))
    parts = [
        '<div class="tree-box">',
        '<svg viewBox="0 0 300 330" xmlns="http://www.w3.org/2000/svg">',
        '<defs><radialGradient id="glow"><stop offset="0" stop-color="#fff3a0" stop-opacity=".9"/>'
        '<stop offset="1" stop-color="#ffd23f" stop-opacity="0"/></radialGradient></defs>',
        '<rect x="136" y="285" width="28" height="35" rx="3" fill="#6b4226"/>',
        '<polygon points="150,140 25,290 275,290" fill="#1b6b3a"/>',
        '<polygon points="150,85 50,215 250,215" fill="#1f7d44"/>',
        '<polygon points="150,40 75,140 225,140" fill="#299a52"/>',
        '<g class="star-glow">',
        '<circle cx="150" cy="30" r="26" fill="url(#glow)"/>',
        '<polygon points="150,10 156,24 171,24 159,33 163,48 150,39 137,48 141,33 129,24 144,24" fill="#ffd23f" stroke="#fff3a0" stroke-width="1"/>',
        "</g></svg>",
    ]
    for n, (_, row) in enumerate(watched_rows.head(shown).iterrows()):
        x, y = slots[n]
        c = ORNAMENT_COLORS[n % len(ORNAMENT_COLORS)]
        date = fmt_date(row["Date Watched"])
        tip = html.escape(f"{row['Title']}\n{'Watched ' + date if date else 'Watched (date not recorded)'}", quote=True)
        tip = tip.replace("\n", "&#10;")
        delay = (n * 0.37) % 3
        parts.append(
            f'<div class="orn" tabindex="0" role="img" data-tip="{tip}" aria-label="{tip}" '
            f'style="left:{x / 3:.2f}%;top:{y / 3.3:.2f}%;--c:{c};animation-delay:-{delay:.2f}s"></div>'
        )
    parts.append("</div>")
    return "".join(parts), len(watched_rows) - shown


# ==========================================
# DATA
# ==========================================
festive_css()

conn = st.connection("gsheets", type=GSheetsConnection)
# ttl=0 so edits made in the Google Sheet show up immediately
df = conn.read(worksheet="Movies", ttl=0)

for col in REQUIRED_COLUMNS:
    if col not in df.columns:
        df[col] = ""
df = df.dropna(subset=["Title"]).reset_index(drop=True)
df["Title"] = df["Title"].astype(str).str.strip()
df["Platform"] = df["Platform"].fillna("")
df["Watched"] = df["Watched"].fillna("").astype(str)
df["Date Watched"] = df["Date Watched"].fillna("").astype(str)


def is_watched(series):
    return series.str.strip().str.lower() == "yes"


def sort_key(titles):
    """Alphabetical, ignoring case and a leading 'The ' / 'A ' / 'An '."""
    return titles.str.lower().str.replace(r"^(the|a|an)\s+", "", regex=True)


def today_str():
    return datetime.now(TIMEZONE).strftime("%Y-%m-%d")


def mark_watched(frame, where):
    frame.loc[where, "Watched"] = "Yes"
    frame.loc[where, "Date Watched"] = today_str()


def mark_unwatched(frame, where):
    frame.loc[where, "Watched"] = ""
    frame.loc[where, "Date Watched"] = ""


def save(new_df):
    conn.update(worksheet="Movies", data=new_df)


watched_mask = is_watched(df["Watched"])
unwatched_df = df[~watched_mask]
watched_count = int(watched_mask.sum())
watched_df = df[watched_mask].sort_values(["Date Watched", "Title"], key=lambda c: c.str.lower())

if "selected_movie" not in st.session_state:
    st.session_state.selected_movie = None
if "reset_n" not in st.session_state:
    st.session_state.reset_n = 0

# Drop the picked movie if it was deleted / marked watched from the Manage tab
sel = st.session_state.selected_movie
if sel is not None and sel["Title"] not in set(unwatched_df["Title"]):
    st.session_state.selected_movie = None

# --- HEADER ---
st.title("🎅 Christmas Movie Picker")
st.markdown("### *For You & Mom*")

tab1, tab2, tab3 = st.tabs(["🍿 Pick a Movie", "➕ Add Movie", "📋 Manage Movies"])

# ==========================================
# TAB 1: PICK A MOVIE
# ==========================================
with tab1:
    left, right = st.columns([3, 2], gap="large")

    with left:
        platforms = sorted({p for p in unwatched_df["Platform"] if p})
        use_filter = st.checkbox("Filter by Streaming Service?")
        if use_filter and platforms:
            selected_platform = st.selectbox("Which service?", platforms)
            pool = unwatched_df[unwatched_df["Platform"] == selected_platform]
        else:
            pool = unwatched_df

        st.divider()

        c1, c2 = st.columns([1, 1])
        with c1:
            if st.button("🎁 PICK A MOVIE", type="primary", use_container_width=True):
                if not pool.empty:
                    st.session_state.selected_movie = pool.sample(1).iloc[0]
                else:
                    st.error("No movies left to watch in this category! Time to add more.")
        with c2:
            if st.button("🔄 Draw Again", use_container_width=True):
                st.session_state.selected_movie = None
                st.rerun()

        movie = st.session_state.selected_movie
        if movie is not None:
            st.success(f"### Tonight's Movie: **{movie['Title']}**")
            st.info(f"📺 Watch it on: **{movie['Platform']}**")

            st.markdown("---")
            st.write("Finished watching?")
            if st.button(f"✅ Mark '{movie['Title']}' as Watched"):
                mark_watched(df, (df["Title"] == movie["Title"]) & ~watched_mask)
                save(df)
                st.balloons()
                st.session_state.selected_movie = None
                st.toast("Ornament added to the tree! 🎄")
                st.rerun()
        elif unwatched_df.empty and not df.empty:
            st.success("🎉 You've watched every movie on the list! Add more, or start a new season in the Manage tab.")

    with right:
        tree, overflow = tree_html(watched_df)
        st.markdown(f'<div class="tree-wrap">{tree}</div>', unsafe_allow_html=True)
        st.markdown(
            f'<div class="tree-wrap tree-caption">{watched_count} of {len(df)} movies watched</div>',
            unsafe_allow_html=True,
        )
        if overflow > 0:
            st.caption(f"The tree is full! (+{overflow} more ornaments than fit)")
        elif watched_count:
            st.caption("Tap or hover an ornament to see the movie.")

# ==========================================
# TAB 2: ADD MOVIE
# ==========================================
with tab2:
    with st.form("add_movie_form", clear_on_submit=True):
        new_title = st.text_input("Movie Title")
        new_platform = st.selectbox("Platform", PLATFORMS)
        submitted = st.form_submit_button("Add to Database")

        if submitted and new_title.strip():
            new_row = pd.DataFrame([{"Title": new_title.strip(), "Platform": new_platform, "Watched": ""}])
            save(pd.concat([df, new_row], ignore_index=True))
            st.success(f"Added '{new_title.strip()}' to the list!")
            st.rerun()

# ==========================================
# TAB 3: MANAGE MOVIES
# ==========================================
with tab3:
    search = st.text_input("🔍 Search movies", placeholder="Type part of a title or platform…")
    view = st.radio("Show", ["All", "Unwatched", "Watched"], horizontal=True)

    if df.empty:
        st.info("No movies yet. Add some in the Add Movie tab!")

    if not df.empty:
        h_title, h_plat, h_status, h_action, _ = st.columns([3, 2, 4, 3, 1])
        h_title.markdown("**Movie**")
        h_plat.markdown("**Platform**")
        h_status.markdown("**Status**")
        h_action.markdown("**Change status**")

    shown_rows = 0
    # Sorted A-Z for display only; idx stays the row's real position so edits hit the right row
    for idx, row in df.sort_values("Title", key=sort_key).iterrows():
        watched = bool(watched_mask.iloc[idx])
        if view == "Unwatched" and watched:
            continue
        if view == "Watched" and not watched:
            continue
        q = search.strip().lower()
        if q and q not in row["Title"].lower() and q not in row["Platform"].lower():
            continue
        shown_rows += 1

        c_title, c_plat, c_status, c_watch, c_del = st.columns([3, 2, 4, 3, 1], vertical_alignment="center")
        c_title.markdown(f"**{row['Title']}**")
        c_plat.write(row["Platform"] or "—")
        when = fmt_date(row["Date Watched"]) if watched else ""
        c_status.write(("✅ Watched" + (f" · {when}" if when else "")) if watched else "🎬 Not watched")

        if watched:
            if c_watch.button("↩️ Mark as not watched", key=f"unwatch_{idx}", use_container_width=True):
                mark_unwatched(df, idx)
                save(df)
                st.rerun()
        else:
            if c_watch.button("✅ Mark as watched", key=f"watch_{idx}", use_container_width=True):
                mark_watched(df, idx)
                save(df)
                st.toast(f"Ornament added for '{row['Title']}'! 🎄")
                st.rerun()

        if c_del.button("🗑️", key=f"del_{idx}", help="Delete this movie"):
            save(df.drop(index=idx).reset_index(drop=True))
            st.rerun()

    if not df.empty and shown_rows == 0:
        st.info("No movies match.")

    st.caption("You can also edit this data directly in the Google Sheet if you need to fix a typo.")

    st.divider()
    st.markdown("### 🎄 New Christmas Season")
    st.write("Clears the Watched column for every movie so the tree is bare again. Your movie list stays.")
    confirm = st.checkbox("I'm sure, reset all watch history", key=f"confirm_reset_{st.session_state.reset_n}")
    if st.button("🔁 Reset Watch History", disabled=not confirm):
        df["Watched"] = ""
        df["Date Watched"] = ""
        save(df)
        st.session_state.reset_n += 1
        st.session_state.selected_movie = None
        st.toast("Fresh start! Happy new season 🎅")
        st.rerun()