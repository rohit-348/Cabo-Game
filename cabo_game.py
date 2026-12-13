"""
CABO — Mobile-First Single-Screen Multiplayer Card Game (2 to 6 Players)
Zero-Scroll Phone Viewport Edition for Streamlit Community Cloud
"""
from __future__ import annotations

import random
import string
import threading
import time
import streamlit as st

st.set_page_config(
    page_title="CABO Online",
    page_icon="🃏",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# --------------------------------------------------------------------------- #
# Mobile-First Zero-Scroll Casino Felt Table CSS
# --------------------------------------------------------------------------- #
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@700;900&family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap');

html, body, .stApp, .stApp p, .stApp label, .stApp input,
.stApp [data-testid="stMarkdownContainer"] * {
  font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
}

/* Deep Emerald Casino Felt Table Background */
.stApp {
  background: radial-gradient(circle at 50% 25%, #065F46 0%, #064E3B 45%, #022C22 100%) !important;
  color: #F8FAFC !important;
  overflow-x: hidden !important;
}

#MainMenu, footer, [data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stDecoration"] {
  display: none !important;
}

.block-container {
  padding: 0.35rem 0.55rem 0.5rem 0.55rem !important;
  max-width: 960px !important;
}

/* CRITICAL FOR MOBILE: Prevent Streamlit columns from stacking vertically on phones! */
div[data-testid="stHorizontalBlock"] {
  display: flex !important;
  flex-direction: row !important;
  flex-wrap: nowrap !important;
  gap: 0.35rem !important;
  align-items: stretch !important;
}
div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] {
  min-width: 0 !important;
  flex: 1 1 0% !important;
  width: auto !important;
}
/* Proportional column ratios on mobile for center table (Deck | Discard | Controls) */
.center-table-marker + div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"]:nth-child(1) {
  flex: 0.88 1 0% !important;
}
.center-table-marker + div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"]:nth-child(2) {
  flex: 0.88 1 0% !important;
}
.center-table-marker + div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"]:nth-child(3) {
  flex: 1.85 1 0% !important;
}

/* Compact vertical spacing between blocks */
div[data-testid="stVerticalBlock"] {
  gap: 0.32rem !important;
}

.stMarkdown, .stCaption, label, h1, h2, h3, h4 {
  color: #F8FAFC !important;
}

/* Compact Touch-Friendly Game Buttons */
.stButton > button, [data-testid="stPopover"] > button {
  border-radius: 9px !important;
  font-weight: 800 !important;
  font-size: 0.72rem !important;
  padding: 0.22rem 0.35rem !important;
  min-height: 1.95rem !important;
  height: auto !important;
  line-height: 1.15 !important;
  border: 1px solid rgba(255, 255, 255, 0.25) !important;
  background: rgba(6, 78, 59, 0.9) !important;
  color: #ECFDF5 !important;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.3) !important;
  white-space: nowrap !important;
  overflow: hidden !important;
  text-overflow: ellipsis !important;
}
.stButton > button:hover {
  border-color: #FBBF24 !important;
}
.stButton > button[kind="primary"] {
  background: linear-gradient(135deg, #F59E0B 0%, #D97706 100%) !important;
  color: #1C1917 !important;
  border: 1px solid #FDE68A !important;
}
.stButton > button:disabled {
  opacity: 0.42 !important;
}

/* Inputs & Selectboxes */
div[data-testid="stTextInput"] input,
div[data-baseweb="select"] > div {
  background: rgba(2, 44, 34, 0.92) !important;
  color: #FFFFFF !important;
  border: 1px solid rgba(251, 191, 36, 0.5) !important;
  border-radius: 8px !important;
  min-height: 1.95rem !important;
  font-size: 0.78rem !important;
  padding-top: 2px !important;
  padding-bottom: 2px !important;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
  background: rgba(2, 44, 34, 0.68) !important;
  border: 1px solid rgba(251, 191, 36, 0.35) !important;
  border-radius: 12px !important;
  padding: 0.45rem 0.55rem !important;
}

/* Top Slim Casino Header Bar */
.cabo-topbar {
  background: linear-gradient(135deg, #022C22 0%, #064E3B 50%, #022C22 100%);
  border: 1.5px solid #F59E0B;
  border-radius: 12px;
  padding: 6px 12px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.38);
}
.cabo-logo {
  font-family: 'Cinzel', serif !important;
  font-size: 1.15rem;
  font-weight: 900;
  letter-spacing: 0.1em;
  background: linear-gradient(180deg, #FEF08A 0%, #F59E0B 65%, #B45309 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  line-height: 1;
}
.cabo-meta {
  font-size: 0.68rem;
  color: #A7F3D0;
  font-weight: 700;
}
.room-chip {
  background: #0F172A;
  border: 1.5px dashed #FBBF24;
  color: #FDE68A;
  padding: 3px 10px;
  border-radius: 999px;
  font-weight: 800;
  font-size: 0.74rem;
  letter-spacing: 0.08em;
}

/* Single-Line Turn Status HUD */
.hud-bar {
  border-radius: 9px;
  padding: 5px 10px;
  font-weight: 800;
  font-size: 0.78rem;
  text-align: center;
  background: rgba(2, 44, 34, 0.88);
  border: 1px solid rgba(167, 243, 208, 0.35);
  color: #ECFDF5;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.hud-bar.my-turn {
  background: linear-gradient(90deg, rgba(245, 158, 11, 0.28), rgba(16, 185, 129, 0.32), rgba(245, 158, 11, 0.28));
  border: 1.5px solid #FBBF24;
  color: #FEF08A;
}
.hud-bar.caho-alert {
  background: linear-gradient(90deg, #7F1D1D, #B91C1C, #7F1D1D);
  border: 1.5px solid #FCA5A5;
  color: #FFFFFF;
  animation: pulseCabo 1.4s infinite;
}
@keyframes pulseCabo {
  0%, 100% { box-shadow: 0 0 8px rgba(239, 68, 68, 0.5); }
  50% { box-shadow: 0 0 18px rgba(252, 165, 165, 0.9); }
}

/* Compact Opponent Seat Pods */
.seat-pod {
  background: rgba(2, 44, 34, 0.82);
  border: 1px solid rgba(167, 243, 208, 0.28);
  border-radius: 9px;
  padding: 4px 5px;
  text-align: center;
}
.seat-pod.active-seat {
  border: 1.5px solid #FBBF24;
  background: rgba(6, 95, 70, 0.96);
  box-shadow: 0 0 10px rgba(251, 191, 36, 0.35);
}
.mini-fan {
  display: flex;
  justify-content: center;
  gap: 2px;
  margin-top: 2px;
}
.mini-card {
  width: 9px;
  height: 13px;
  border-radius: 2px;
  background: linear-gradient(135deg, #1E1B4B, #4338CA);
  border: 1px solid #FBBF24;
  display: inline-block;
}

/* Compact Playing Cards Sized for Zero-Scroll Phone Screen */
.play-card {
  border-radius: 10px;
  padding: 5px 6px;
  height: 88px;
  background: linear-gradient(165deg, #FFFFFF 0%, #F1F5F9 100%);
  border: 1.5px solid #E2E8F0;
  box-shadow: 0 4px 10px rgba(0, 0, 0, 0.4);
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 4px;
  user-select: none;
}
.play-card.red {
  color: #DC2626 !important;
  border-color: #FCA5A5;
}
.play-card.black {
  color: #0F172A !important;
  border-color: #CBD5E1;
}
.play-card.joker {
  color: #6D28D9 !important;
  border-color: #C4B5FD;
  background: linear-gradient(165deg, #FFFFFF 0%, #F5F3FF 100%);
}
.corner-tl {
  align-self: flex-start;
  font-size: 0.72rem;
  font-weight: 800;
  line-height: 1;
}
.center-pip {
  font-size: 1.35rem;
  font-weight: 900;
  line-height: 1;
}
.pts-pill {
  font-size: 0.58rem;
  font-weight: 800;
  padding: 1px 6px;
  border-radius: 999px;
  background: #0F172A;
  color: #FDE68A !important;
}

/* Compact Ornate Royal Card Back */
.card-back-royal {
  border-radius: 10px;
  padding: 5px;
  height: 88px;
  background: radial-gradient(circle at center, #312E81 0%, #1E1B4B 75%, #0F172A 100%);
  border: 1.5px solid #F59E0B;
  box-shadow: 0 4px 10px rgba(0, 0, 0, 0.42);
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  margin-bottom: 4px;
}
.card-back-inner {
  border: 1px dashed rgba(253, 230, 138, 0.65);
  border-radius: 7px;
  width: 100%;
  height: 74px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
}
.card-back-title {
  font-family: 'Cinzel', serif !important;
  font-size: 0.92rem;
  font-weight: 900;
  letter-spacing: 0.08em;
  color: #FDE68A !important;
}
.card-slot-tag {
  font-size: 0.56rem;
  font-weight: 700;
  color: #A7F3D0 !important;
  letter-spacing: 0.04em;
  margin-bottom: 2px;
}
.deck-stack {
  box-shadow: 0 2px 0 #1E1B4B, 0 3px 0 #F59E0B, 0 6px 12px rgba(0, 0, 0, 0.5) !important;
}

/* Compact Live Ticker */
.ticker-line {
  font-size: 0.68rem;
  color: #D1FAE5 !important;
  padding: 3px 6px;
  border-left: 2px solid #F59E0B;
  background: rgba(6, 78, 59, 0.55);
  border-radius: 0 5px 5px 0;
  margin-bottom: 3px;
  line-height: 1.25;
}
.pile-label {
  text-align: center;
  font-weight: 800;
  font-size: 0.65rem;
  color: #FDE68A;
  letter-spacing: 0.05em;
  margin-bottom: 2px;
}
</style>
"""


# --------------------------------------------------------------------------- #
# Shared Server-Wide Room Store + Automatic Inactive Room Cleanup
# --------------------------------------------------------------------------- #
ROOM_TTL_SECONDS = 3 * 3600


@st.cache_resource
def get_server_store() -> dict:
    return {
        "rooms": {},
        "lock": threading.RLock(),
    }


STORE = get_server_store()
LOCK: threading.RLock = STORE["lock"]
ROOMS: dict = STORE["rooms"]


def cleanup_stale_rooms() -> int:
    now = time.time()
    removed = 0
    with LOCK:
        stale_codes = [
            code
            for code, r in ROOMS.items()
            if not r.get("players") or (now - r.get("updated_at", now)) > ROOM_TTL_SECONDS
        ]
        for code in stale_codes:
            ROOMS.pop(code, None)
            removed += 1
    return removed


def touch_room(room: dict) -> None:
    room["updated_at"] = time.time()


# --------------------------------------------------------------------------- #
# Deck & CABO Rules Helpers
# --------------------------------------------------------------------------- #
SUITS = ["♠", "♥", "♦", "♣"]
RANKS = ["A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K"]


def build_deck() -> list[dict]:
    deck = []
    for suit in SUITS:
        for rank in RANKS:
            if rank == "A":
                pts = 1
            elif rank in ["2", "3", "4", "5", "6", "7", "8", "9", "10"]:
                pts = int(rank)
            elif rank == "J":
                pts = 11
            elif rank == "Q":
                pts = 12
            elif rank == "K":
                pts = 0 if suit in ["♥", "♦"] else 13
            else:
                pts = 0
            deck.append({"rank": rank, "suit": suit, "points": pts})
    deck.append({"rank": "JOKER", "suit": "★", "points": 0})
    deck.append({"rank": "JOKER", "suit": "★", "points": 0})
    random.shuffle(deck)
    return deck


def card_power(card: dict) -> str | None:
    r = card["rank"]
    if r in ["7", "8"]:
        return "PEEK_OWN"
    if r in ["9", "10"]:
        return "SPY_OPP"
    if r in ["J", "Q"]:
        return "BLIND_SWAP"
    if r == "K" and card["suit"] in ["♠", "♣"]:
        return "KING_LOOK_SWAP"
    return None


def power_label(power: str | None) -> str:
    return {
        "PEEK_OWN": "👁️ Peek 1 own card",
        "SPY_OPP": "🕵️ Spy 1 opponent card",
        "BLIND_SWAP": "🔄 Blind Swap",
        "KING_LOOK_SWAP": "👑 Black King: Spy & Swap",
    }.get(power or "", "")


def render_card_html(
    card: dict,
    face_up: bool = True,
    slot_label: str = "",
    is_deck: bool = False,
) -> str:
    if not face_up:
        stack_cls = "deck-stack" if is_deck else ""
        sub_txt = slot_label if slot_label else "TAP"
        return (
            f'<div class="card-back-royal {stack_cls}">'
            f'<div class="card-back-inner">'
            f'<div class="card-slot-tag">{sub_txt}</div>'
            f'<div class="card-back-title">CABO</div>'
            f'<div style="font-size:0.58rem;color:#FBBF24;">♠♥♦♣</div>'
            f'</div>'
            f'</div>'
        )

    rank = card["rank"]
    suit = card["suit"]
    pts = card["points"]
    if rank == "JOKER":
        cls = "joker"
        corner = "★"
        center = "🃏"
    elif suit in ["♥", "♦"]:
        cls = "red"
        corner = f"{rank}{suit}"
        center = f"{rank}{suit}"
    else:
        cls = "black"
        corner = f"{rank}{suit}"
        center = f"{rank}{suit}"

    slot_badge = f'<span style="font-size:0.56rem;color:#64748B;font-weight:700;">{slot_label}</span>' if slot_label else ""
    return (
        f'<div class="play-card {cls}">'
        f'<div style="width:100%;display:flex;justify-content:space-between;align-items:center;">'
        f'<span class="corner-tl">{corner}</span>{slot_badge}'
        f'</div>'
        f'<div class="center-pip">{center}</div>'
        f'<span class="pts-pill">{pts} PT{"S" if pts != 1 else ""}</span>'
        f'</div>'
    )


def gen_room_code() -> str:
    while True:
        code = "".join(random.choices(string.ascii_uppercase + string.digits, k=5))
        if code not in ROOMS:
            return code


def gen_player_id() -> str:
    return "".join(random.choices(string.ascii_lowercase + string.digits, k=10))


def log_event(room: dict, msg: str) -> None:
    room["logs"].append(msg)
    if len(room["logs"]) > 16:
        room["logs"] = room["logs"][-16:]
    touch_room(room)


def draw_from_deck(room: dict) -> dict:
    if not room["deck"]:
        if len(room["discard"]) > 1:
            top = room["discard"].pop()
            room["deck"] = room["discard"][:]
            random.shuffle(room["deck"])
            room["discard"] = [top]
            log_event(room, "♻️ Discard pile reshuffled into Deck.")
        else:
            room["deck"] = build_deck()
    touch_room(room)
    return room["deck"].pop()


# --------------------------------------------------------------------------- #
# Game State Transitions
# --------------------------------------------------------------------------- #
def start_round(room: dict) -> None:
    deck = build_deck()
    room["deck"] = deck
    room["discard"] = [deck.pop()]
    room["phase"] = "PEEK_INITIAL"
    room["turn_idx"] = 0
    room["turn_stage"] = "CHOOSE_DRAW"
    room["drawn_card"] = None
    room["drawn_from"] = None
    room["active_power"] = None
    room["temp_peek"] = None
    room["cabo_caller"] = None
    room["final_turns_left"] = 0
    room["round_num"] = room.get("round_num", 0) + 1
    room["logs"] = []

    for p in room["players"]:
        p["hand"] = [deck.pop() for _ in range(4)]
        p["initial_peek_done"] = False
        p["initial_peek_indices"] = []

    log_event(room, f"🎲 Round {room['round_num']} dealt! Peek at 2 cards.")


def finish_turn(room: dict) -> None:
    room["drawn_card"] = None
    room["drawn_from"] = None
    room["active_power"] = None
    room["temp_peek"] = None
    room["turn_stage"] = "CHOOSE_DRAW"

    if room["cabo_caller"] is not None:
        room["final_turns_left"] -= 1
        if room["final_turns_left"] <= 0:
            end_round(room)
            return

    room["turn_idx"] = (room["turn_idx"] + 1) % len(room["players"])
    nxt = room["players"][room["turn_idx"]]["name"]
    log_event(room, f"👉 Turn: **{nxt}**")


def end_round(room: dict) -> None:
    room["phase"] = "ROUND_OVER"
    scores = []
    for p in room["players"]:
        hand_pts = sum(c["points"] for c in p["hand"])
        scores.append((p, hand_pts))

    min_pts = min(s for _, s in scores)
    caller_id = room["cabo_caller"]

    for p, hand_pts in scores:
        if p["id"] == caller_id:
            if hand_pts == min_pts:
                p["round_delta"] = 0
                p["total_score"] += 0
            else:
                p["round_delta"] = hand_pts + 10
                p["total_score"] += hand_pts + 10
        else:
            p["round_delta"] = hand_pts
            p["total_score"] += hand_pts

    caller_name = next((p["name"] for p in room["players"] if p["id"] == caller_id), "Player")
    log_event(room, f"🏁 Round {room['round_num']} ended! **{caller_name}** called CABO!")


# --------------------------------------------------------------------------- #
# Session Identity Setup
# --------------------------------------------------------------------------- #
if "player_id" not in st.session_state:
    st.session_state["player_id"] = gen_player_id()
if "player_name" not in st.session_state:
    st.session_state["player_name"] = ""
if "room_code" not in st.session_state:
    st.session_state["room_code"] = ""

qp_room = st.query_params.get("room", "").strip().upper()
if qp_room and not st.session_state["room_code"]:
    st.session_state["prefill_room"] = qp_room


def render_rules_popover() -> None:
    with st.popover("❓ Rules", use_container_width=True):
        st.markdown(
            """
            **Objective:** Lowest total points in your hand wins!
            - **Start:** Peek at **any 2** of your 4 face-down cards once.
            - **Values:** Joker / Red K (`♥♦`) = **0** · A = **1** · 2–10 = **face** · J = **11** · Q = **12** · Black K (`♠♣`) = **13**
            - **Powers (Draw from Deck & Discard):**
              - **7/8:** Peek 1 own card
              - **9/10:** Spy 1 opponent card
              - **J/Q:** Blind Swap (yours ↔ opponent)
              - **Black K:** Spy opponent + optional swap
            - **⚡ Match:** Tap anytime to shed a card matching top discard!
            - **📣 CABO:** Call on your turn when lowest—others get 1 final turn.
            """
        )


# --------------------------------------------------------------------------- #
# Lobby View (Compact Single-Screen Phone Entry)
# --------------------------------------------------------------------------- #
def render_lobby() -> None:
    cleanup_stale_rooms()

    st.markdown(
        '<div class="cabo-topbar">'
        '<div><div class="cabo-logo">🃏 CABO</div>'
        '<div class="cabo-meta">2–6 Players · Real-Time Table</div></div>'
        '<div class="room-chip">ONLINE</div>'
        '</div>',
        unsafe_allow_html=True,
    )

    with st.container(border=True):
        c_name, c_rule = st.columns([3.5, 1.1], vertical_alignment="bottom")
        name = c_name.text_input(
            "Your Nickname",
            value=st.session_state["player_name"],
            placeholder="Enter nickname...",
            max_chars=16,
        )
        with c_rule:
            render_rules_popover()

        tab_create, tab_join = st.tabs(["✨ Create Table", "🚪 Join Table"])

        with tab_create:
            if st.button("🎲 Create CABO Room", type="primary", use_container_width=True):
                if not name.strip():
                    st.error("Enter nickname first.")
                else:
                    with LOCK:
                        cleanup_stale_rooms()
                        code = gen_room_code()
                        pid = st.session_state["player_id"]
                        ROOMS[code] = {
                            "code": code,
                            "host_id": pid,
                            "phase": "LOBBY",
                            "round_num": 0,
                            "players": [
                                {
                                    "id": pid,
                                    "name": name.strip(),
                                    "hand": [],
                                    "total_score": 0,
                                    "round_delta": 0,
                                    "initial_peek_done": False,
                                    "initial_peek_indices": [],
                                }
                            ],
                            "deck": [],
                            "discard": [],
                            "turn_idx": 0,
                            "turn_stage": "CHOOSE_DRAW",
                            "drawn_card": None,
                            "drawn_from": None,
                            "active_power": None,
                            "temp_peek": None,
                            "cabo_caller": None,
                            "final_turns_left": 0,
                            "logs": [f"🎉 {name.strip()} opened table {code}."],
                            "updated_at": time.time(),
                        }
                    st.session_state["player_name"] = name.strip()
                    st.session_state["room_code"] = code
                    st.query_params["room"] = code
                    st.rerun()

        with tab_join:
            default_code = st.session_state.get("prefill_room", "")
            j_c1, j_c2 = st.columns([1.4, 1.2], vertical_alignment="bottom")
            join_code = j_c1.text_input(
                "Room Code",
                value=default_code,
                placeholder="e.g. K9P2A",
                max_chars=6,
            ).strip().upper()

            with j_c2:
                if st.button("🔗 Join Room", type="primary", use_container_width=True):
                    if not name.strip():
                        st.error("Enter nickname first.")
                    else:
                        with LOCK:
                            cleanup_stale_rooms()
                            if not join_code or join_code not in ROOMS:
                                st.error("Code not found.")
                                return
                            room = ROOMS[join_code]
                            pid = st.session_state["player_id"]
                            existing = next((p for p in room["players"] if p["id"] == pid), None)
                            if existing:
                                existing["name"] = name.strip()
                            elif room["phase"] != "LOBBY":
                                st.error("Round already started.")
                                return
                            elif len(room["players"]) >= 6:
                                st.error("Table full (6/6).")
                                return
                            else:
                                room["players"].append(
                                    {
                                        "id": pid,
                                        "name": name.strip(),
                                        "hand": [],
                                        "total_score": 0,
                                        "round_delta": 0,
                                        "initial_peek_done": False,
                                        "initial_peek_indices": [],
                                    }
                                )
                                log_event(room, f"👋 **{name.strip()}** joined!")
                            touch_room(room)

                        st.session_state["player_name"] = name.strip()
                        st.session_state["room_code"] = join_code
                        st.query_params["room"] = join_code
                        st.rerun()


# --------------------------------------------------------------------------- #
# Live Synchronized Game Table (Single-Viewport Phone Layout)
# --------------------------------------------------------------------------- #
@st.fragment(run_every=1.5)
def render_live_table(code: str, pid: str) -> None:
    with LOCK:
        cleanup_stale_rooms()
        room = ROOMS.get(code)
        if room is None:
            st.warning("Table closed after 3h inactivity.")
            if st.button("Back to Lobby"):
                st.session_state["room_code"] = ""
                st.query_params.clear()
                st.rerun()
            return

        me = next((p for p in room["players"] if p["id"] == pid), None)
        if me is None:
            st.session_state["room_code"] = ""
            st.query_params.clear()
            st.rerun()
            return

        # Ultra-Compact Top Header + Rules + Leave in 1 Strip
        h1, h2, h3 = st.columns([3.4, 0.9, 0.9], vertical_alignment="center")
        with h1:
            st.markdown(
                f'<div class="cabo-topbar">'
                f'<div><div class="cabo-logo">🃏 CABO · R{max(1, room["round_num"])}</div>'
                f'<div class="cabo-meta">{len(room["players"])}/6 Seated · Pts: {me["total_score"]}</div></div>'
                f'<div class="room-chip">{code}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )
        with h2:
            render_rules_popover()
        with h3:
            if st.button("🚪 Exit", use_container_width=True):
                room["players"] = [p for p in room["players"] if p["id"] != pid]
                if not room["players"]:
                    ROOMS.pop(code, None)
                else:
                    if room["host_id"] == pid:
                        room["host_id"] = room["players"][0]["id"]
                    if room["turn_idx"] >= len(room["players"]):
                        room["turn_idx"] = 0
                    log_event(room, f"🚶 **{me['name']}** left.")
                st.session_state["room_code"] = ""
                st.query_params.clear()
                st.rerun()

        # ---------------- PHASE 1: WAITING LOBBY ---------------- #
        if room["phase"] == "LOBBY":
            with st.container(border=True):
                st.markdown(f"**🪑 Waiting Lobby ({len(room['players'])}/6) — Share Code `{code}`**")
                seat_cols = st.columns(len(room["players"]))
                for idx, p in enumerate(room["players"]):
                    crown = "👑" if p["id"] == room["host_id"] else "🪑"
                    you = "*" if p["id"] == pid else ""
                    with seat_cols[idx]:
                        st.markdown(
                            f'<div class="seat-pod active-seat">'
                            f'<div style="font-size:0.75rem;font-weight:800;">{crown} {p["name"]}{you}</div>'
                            f'<div class="mini-fan"><span class="mini-card"></span><span class="mini-card"></span><span class="mini-card"></span><span class="mini-card"></span></div>'
                            f'</div>',
                            unsafe_allow_html=True,
                        )

                if pid == room["host_id"]:
                    if st.button(
                        "🎲 Deal Cards & Start CABO" if len(room["players"]) >= 2 else "⏳ Need 2+ Players to Start",
                        type="primary",
                        disabled=len(room["players"]) < 2,
                        use_container_width=True,
                    ):
                        start_round(room)
                        st.rerun()
                else:
                    st.info("Waiting for host to deal cards...")
            return

        # ---------------- PHASE 2: INITIAL 2-CARD PEEK ---------------- #
        if room["phase"] == "PEEK_INITIAL":
            st.markdown(
                '<div class="hud-bar my-turn">👀 OPENING PEEK: Tap any 2 cards to memorize!</div>',
                unsafe_allow_html=True,
            )

            peeked = me["initial_peek_indices"]
            cols = st.columns(4)
            for i in range(4):
                with cols[i]:
                    is_shown = i in peeked
                    st.markdown(
                        render_card_html(me["hand"][i], face_up=is_shown, slot_label=f"#{i + 1}"),
                        unsafe_allow_html=True,
                    )
                    if not me["initial_peek_done"] and not is_shown and len(peeked) < 2:
                        if st.button(f"👁️ #{i + 1}", key=f"init_peek_{i}", use_container_width=True):
                            peeked.append(i)
                            touch_room(room)
                            st.rerun()

            if len(peeked) == 2 and not me["initial_peek_done"]:
                if st.button("✅ Memorized — Ready!", type="primary", use_container_width=True):
                    me["initial_peek_done"] = True
                    log_event(room, f"✅ **{me['name']}** ready.")
                    if all(p["initial_peek_done"] for p in room["players"]):
                        room["phase"] = "PLAYING"
                        first_p = room["players"][room["turn_idx"]]["name"]
                        log_event(room, f"🔥 **{first_p}** goes first!")
                    st.rerun()
            elif me["initial_peek_done"]:
                waiting = [p["name"] for p in room["players"] if not p["initial_peek_done"]]
                st.caption(f"Waiting for {', '.join(waiting)}...")
            return

        # ---------------- PHASE 3: ROUND OVER / SCOREBOARD ---------------- #
        if room["phase"] == "ROUND_OVER":
            st.markdown(
                '<div class="hud-bar caho-alert">🏆 ROUND OVER — Hands Revealed!</div>',
                unsafe_allow_html=True,
            )

            ranked = sorted(room["players"], key=lambda x: x["total_score"])
            for rank_i, p in enumerate(ranked, start=1):
                medal = "🥇" if rank_i == 1 else ("🥈" if rank_i == 2 else ("🥉" if rank_i == 3 else f"#{rank_i}"))
                caller_badge = " 📣CABO" if p["id"] == room["caho_caller"] else ""
                cards_str = " ".join(f"[{c['rank']}{c['suit']}:{c['points']}]" for c in p["hand"])
                st.markdown(
                    f'<div class="ticker-line">'
                    f'<b>{medal} {p["name"]}{caller_badge}</b> · +{p["round_delta"]} pts (Total: <b>{p["total_score"]}</b>) · {cards_str}'
                    f'</div>',
                    unsafe_allow_html=True,
                )

            if pid == room["host_id"]:
                if st.button("🔄 Deal Next Round", type="primary", use_container_width=True):
                    start_round(room)
                    st.rerun()
            else:
                st.caption("Waiting for host to deal next round...")
            return

        # ---------------- PHASE 4: ACTIVE ZERO-SCROLL GAMEPLAY ---------------- #
        cur_player = room["players"][room["turn_idx"]]
        is_my_turn = cur_player["id"] == pid

        if room["caho_caller"] is not None:
            caller_n = next((p["name"] for p in room["players"] if p["id"] == room["caho_caller"]), "")
            banner_cls = "caho-alert"
            banner_txt = f"🚨 CABO BY {caller_n.upper()}! ({room['final_turns_left']} left) · Turn: {cur_player['name']}"
        elif is_my_turn:
            banner_cls = "my-turn"
            banner_txt = f"⭐ YOUR TURN ({me['name'].upper()}) — Draw or Shout CABO!"
        else:
            banner_cls = ""
            banner_txt = f"⏳ {cur_player['name']}'s turn..."

        st.markdown(f'<div class="hud-bar {banner_cls}">{banner_txt}</div>', unsafe_allow_html=True)

        # Compact Opponents Row (All in 1 horizontal row)
        opponents = [p for p in room["players"] if p["id"] != pid]
        if opponents:
            opp_cols = st.columns(len(opponents))
            for idx, opp in enumerate(opponents):
                with opp_cols[idx]:
                    active_cls = "active-seat" if opp["id"] == cur_player["id"] else ""
                    fan_html = "".join('<span class="mini-card"></span>' for _ in opp["hand"])
                    turn_dot = "🟡" if active_cls else f"{opp['total_score']}p"
                    st.markdown(
                        f'<div class="seat-pod {active_cls}">'
                        f'<div style="font-size:0.72rem;font-weight:800;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">{turn_dot} {opp["name"]}</div>'
                        f'<div class="mini-fan">{fan_html}</div>'
                        f'</div>',
                        unsafe_allow_html=True,
                    )

        # Center Table: Deck | Discard | Action Console (Forced Horizontal via marker)
        st.markdown('<div class="center-table-marker" style="display:none;"></div>', unsafe_allow_html=True)
        mid_l, mid_c, mid_r = st.columns([0.88, 0.88, 1.85])

        with mid_l:
            st.markdown(f"<div class='pile-label'>DECK ({len(room['deck'])})</div>", unsafe_allow_html=True)
            st.markdown(
                render_card_html({}, face_up=False, slot_label="DRAW", is_deck=True),
                unsafe_allow_html=True,
            )
            if is_my_turn and room["turn_stage"] == "CHOOSE_DRAW":
                if st.button("🃏 Draw", type="primary", use_container_width=True):
                    c = draw_from_deck(room)
                    room["drawn_card"] = c
                    room["drawn_from"] = "DECK"
                    room["turn_stage"] = "HOLDING_DRAWN"
                    log_event(room, f"🃏 **{me['name']}** drew from Deck.")
                    st.rerun()

        with mid_c:
            st.markdown("<div class='pile-label'>DISCARD</div>", unsafe_allow_html=True)
            top_discard = room["discard"][-1] if room["discard"] else None
            if top_discard:
                st.markdown(
                    render_card_html(top_discard, face_up=True, slot_label="TOP"),
                    unsafe_allow_html=True,
                )
                if is_my_turn and room["turn_stage"] == "CHOOSE_DRAW":
                    if st.button("♻️ Take", use_container_width=True):
                        c = room["discard"].pop()
                        room["drawn_card"] = c
                        room["drawn_from"] = "DISCARD"
                        room["turn_stage"] = "HOLDING_DRAWN"
                        log_event(room, f"♻️ **{me['name']}** took **{c['rank']}{c['suit']}**.")
                        st.rerun()

        with mid_r:
            with st.container(border=True):
                if is_my_turn and room["turn_stage"] == "CHOOSE_DRAW" and room["caho_caller"] is None:
                    if st.button("📣 SHOUT CABO!", use_container_width=True):
                        room["caho_caller"] = pid
                        room["final_turns_left"] = len(room["players"]) - 1
                        log_event(room, f"🚨 **{me['name']} shouted CABO!**")
                        room["turn_idx"] = (room["turn_idx"] + 1) % len(room["players"])
                        st.rerun()

                if is_my_turn and room["turn_stage"] == "HOLDING_DRAWN" and room["drawn_card"]:
                    dc = room["drawn_card"]
                    c_show, c_act = st.columns([0.9, 1.3], vertical_alignment="center")
                    with c_show:
                        st.markdown(render_card_html(dc, face_up=True, slot_label="HELD"), unsafe_allow_html=True)
                    with c_act:
                        st.caption("Tap **Swap** below or discard:")
                        if room["drawn_from"] == "DECK":
                            pwr = card_power(dc)
                            btn_lbl = "🗑️ Use Power" if pwr else "🗑️ Discard"
                            if st.button(btn_lbl, type="primary", use_container_width=True):
                                room["discard"].append(dc)
                                log_event(room, f"🗑️ **{me['name']}** discarded **{dc['rank']}{dc['suit']}**.")
                                if pwr:
                                    room["active_power"] = pwr
                                    room["turn_stage"] = "USING_POWER"
                                    st.rerun()
                                else:
                                    finish_turn(room)
                                    st.rerun()

                if is_my_turn and room["turn_stage"] == "USING_POWER":
                    pwr = room["active_power"]
                    st.caption(f"**{power_label(pwr)}**")

                    if pwr == "PEEK_OWN":
                        if room["temp_peek"] is None:
                            p_slot = st.selectbox(
                                "Slot",
                                options=list(range(len(me["hand"]))),
                                format_func=lambda x: f"My #{x + 1}",
                                label_visibility="collapsed",
                            )
                            if st.button("👁️ Peek", type="primary", use_container_width=True):
                                room["temp_peek"] = {"target": "OWN", "slot": p_slot}
                                log_event(room, f"👁️ **{me['name']}** peeked own #{p_slot + 1}.")
                                st.rerun()
                        else:
                            s_idx = room["temp_peek"]["slot"]
                            st.markdown(
                                render_card_html(me["hand"][s_idx], face_up=True, slot_label=f"#{s_idx + 1}"),
                                unsafe_allow_html=True,
                            )
                            if st.button("✅ Done", type="primary", use_container_width=True):
                                finish_turn(room)
                                st.rerun()

                    elif pwr in ["SPY_OPP", "KING_LOOK_SWAP"]:
                        if room["temp_peek"] is None:
                            opp_map = {o["id"]: o for o in opponents}
                            s1, s2 = st.columns(2)
                            target_id = s1.selectbox(
                                "Opp",
                                options=list(opp_map.keys()),
                                format_func=lambda oid: opp_map[oid]["name"],
                                label_visibility="collapsed",
                            )
                            target_opp = opp_map[target_id]
                            o_slot = s2.selectbox(
                                "Slot",
                                options=list(range(len(target_opp["hand"]))),
                                format_func=lambda x: f"#{x + 1}",
                                label_visibility="collapsed",
                            )
                            if st.button("🕵️ Spy", type="primary", use_container_width=True):
                                room["temp_peek"] = {"target": "OPP", "opp_id": target_id, "slot": o_slot}
                                log_event(room, f"🕵️ **{me['name']}** spied **{target_opp['name']}** #{o_slot + 1}.")
                                st.rerun()
                        else:
                            info = room["temp_peek"]
                            target_opp = next(o for o in opponents if o["id"] == info["opp_id"])
                            o_slot = info["slot"]
                            st.markdown(
                                render_card_html(
                                    target_opp["hand"][o_slot],
                                    face_up=True,
                                    slot_label=f"{target_opp['name']} #{o_slot + 1}",
                                ),
                                unsafe_allow_html=True,
                            )
                            if pwr == "KING_LOOK_SWAP":
                                my_s = st.selectbox(
                                    "My card",
                                    options=list(range(len(me["hand"]))),
                                    format_func=lambda x: f"Swap My #{x + 1}",
                                    label_visibility="collapsed",
                                )
                                c_sw1, c_sw2 = st.columns(2)
                                if c_sw1.button("🔄 Swap", type="primary", use_container_width=True):
                                    me["hand"][my_s], target_opp["hand"][o_slot] = (
                                        target_opp["hand"][o_slot],
                                        me["hand"][my_s],
                                    )
                                    log_event(room, f"👑 **{me['name']}** swapped #{my_s + 1} ↔ **{target_opp['name']}** #{o_slot + 1}!")
                                    finish_turn(room)
                                    st.rerun()
                                if c_sw2.button("⏭️ Skip", use_container_width=True):
                                    finish_turn(room)
                                    st.rerun()
                            else:
                                if st.button("✅ Done", type="primary", use_container_width=True):
                                    finish_turn(room)
                                    st.rerun()

                    elif pwr == "BLIND_SWAP":
                        opp_map = {o["id"]: o for o in opponents}
                        b1, b2, b3 = st.columns(3)
                        my_s = b1.selectbox(
                            "Mine",
                            options=list(range(len(me["hand"]))),
                            format_func=lambda x: f"My #{x + 1}",
                            label_visibility="collapsed",
                        )
                        target_id = b2.selectbox(
                            "Opp",
                            options=list(opp_map.keys()),
                            format_func=lambda oid: opp_map[oid]["name"],
                            label_visibility="collapsed",
                        )
                        target_opp = opp_map[target_id]
                        o_slot = b3.selectbox(
                            "Theirs",
                            options=list(range(len(target_opp["hand"]))),
                            format_func=lambda x: f"#{x + 1}",
                            label_visibility="collapsed",
                        )
                        c_b1, c_b2 = st.columns(2)
                        if c_b1.button("🔄 Swap", type="primary", use_container_width=True):
                            me["hand"][my_s], target_opp["hand"][o_slot] = (
                                target_opp["hand"][o_slot],
                                me["hand"][my_s],
                            )
                            log_event(room, f"🔄 **{me['name']}** swapped #{my_s + 1} ↔ **{target_opp['name']}** #{o_slot + 1}!")
                            finish_turn(room)
                            st.rerun()
                        if c_b2.button("⏭️ Skip", use_container_width=True):
                            finish_turn(room)
                            st.rerun()

                # Compact 2-line live table feed
                for entry in reversed(room["logs"][-2:]):
                    st.markdown(f'<div class="ticker-line">{entry}</div>', unsafe_allow_html=True)

        # ---------------- PLAYER'S OWN HAND (SINGLE HORIZONTAL ROW) ---------------- #
        hand_cols = st.columns(max(1, len(me["hand"])))
        for idx, card in enumerate(me["hand"]):
            with hand_cols[idx]:
                st.markdown(
                    render_card_html(card, face_up=False, slot_label=f"#{idx + 1}"),
                    unsafe_allow_html=True,
                )

                if is_my_turn and room["turn_stage"] == "HOLDING_DRAWN" and room["drawn_card"]:
                    if st.button(f"🔄 Swap #{idx + 1}", key=f"swap_slot_{idx}", type="primary", use_container_width=True):
                        old_card = me["hand"][idx]
                        me["hand"][idx] = room["drawn_card"]
                        room["discard"].append(old_card)
                        log_event(room, f"🔄 **{me['name']}** swapped #{idx + 1} → **{old_card['rank']}{old_card['suit']}**.")
                        finish_turn(room)
                        st.rerun()

                elif top_discard and len(me["hand"]) > 1:
                    if st.button(f"⚡ Match #{idx + 1}", key=f"match_slot_{idx}", use_container_width=True):
                        chosen = me["hand"][idx]
                        if chosen["rank"] == top_discard["rank"]:
                            popped = me["hand"].pop(idx)
                            room["discard"].append(popped)
                            log_event(room, f"⚡ **SNAP!** **{me['name']}** matched **{popped['rank']}{popped['suit']}**!")
                        else:
                            penalty = draw_from_deck(room)
                            me["hand"].append(penalty)
                            log_event(room, f"❌ **Miss!** **{me['name']}** drew penalty (+1 card).")
                        st.rerun()


# --------------------------------------------------------------------------- #
# Entrypoint
# --------------------------------------------------------------------------- #
def main() -> None:
    st.markdown(CSS, unsafe_allow_html=True)
    code = st.session_state.get("room_code", "")
    pid = st.session_state["player_id"]
    if not code or code not in ROOMS:
        render_lobby()
    else:
        render_live_table(code, pid)


if __name__ == "__main__":
    main()
