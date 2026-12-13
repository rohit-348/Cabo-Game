"""
CABO — Real-Time Online Multiplayer Card Game (2 to 6 Players)
Casino Felt-Table Edition for Streamlit Community Cloud
"""
from __future__ import annotations

import random
import string
import threading
import time
import streamlit as st

st.set_page_config(
    page_title="CABO Online | Multiplayer Card Game",
    page_icon="🃏",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# --------------------------------------------------------------------------- #
# Casino Felt Table & Playing Card Game UI Styling
# --------------------------------------------------------------------------- #
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@700;900&family=Plus+Jakarta+Sans:wght@400;600;700;800&display=swap');

html, body, .stApp, .stApp p, .stApp label, .stApp input,
.stApp [data-testid="stMarkdownContainer"] * {
  font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
}

/* Deep Emerald Casino Felt Table Background */
.stApp {
  background:
    radial-gradient(circle at 50% 25%, #065F46 0%, #064E3B 42%, #022C22 100%) !important;
  color: #F8FAFC !important;
}

#MainMenu, footer, [data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stDecoration"] {
  display: none !important;
}

.block-container {
  padding: 0.85rem 1.2rem 2.2rem 1.2rem !important;
  max-width: 1120px !important;
}

/* Force crisp dark-table readable text & styled game buttons */
.stMarkdown, .stCaption, label, h1, h2, h3, h4 {
  color: #F8FAFC !important;
}
.stCaption p {
  color: #A7F3D0 !important;
}

/* Game Buttons */
.stButton > button {
  border-radius: 12px !important;
  font-weight: 800 !important;
  letter-spacing: 0.02em !important;
  transition: transform 0.12s ease, box-shadow 0.12s ease !important;
  border: 1px solid rgba(255, 255, 255, 0.22) !important;
  background: rgba(6, 78, 59, 0.85) !important;
  color: #ECFDF5 !important;
  box-shadow: 0 4px 10px rgba(0, 0, 0, 0.28) !important;
}
.stButton > button:hover {
  transform: translateY(-2px) !important;
  border-color: #FBBF24 !important;
  box-shadow: 0 6px 16px rgba(251, 191, 36, 0.28) !important;
}
.stButton > button[kind="primary"] {
  background: linear-gradient(135deg, #F59E0B 0%, #D97706 100%) !important;
  color: #1C1917 !important;
  border: 1px solid #FDE68A !important;
  box-shadow: 0 5px 15px rgba(245, 158, 11, 0.35) !important;
}
.stButton > button[kind="primary"]:hover {
  background: linear-gradient(135deg, #FBBF24 0%, #F59E0B 100%) !important;
}
.stButton > button:disabled {
  opacity: 0.42 !important;
  transform: none !important;
}

/* Inputs & Selectboxes on Felt Table */
div[data-testid="stTextInput"] input,
div[data-baseweb="select"] > div {
  background: rgba(2, 44, 34, 0.88) !important;
  color: #FFFFFF !important;
  border: 1.5px solid rgba(251, 191, 36, 0.45) !important;
  border-radius: 11px !important;
}

/* Tabs */
button[data-baseweb="tab"] {
  color: #A7F3D0 !important;
  font-weight: 700 !important;
}
button[data-baseweb="tab"][aria-selected="true"] {
  color: #FBBF24 !important;
}

/* Containers with border */
div[data-testid="stVerticalBlockBorderWrapper"] {
  background: rgba(2, 44, 34, 0.62) !important;
  border: 1.5px solid rgba(251, 191, 36, 0.32) !important;
  border-radius: 18px !important;
  backdrop-filter: blur(6px);
  box-shadow: 0 10px 28px rgba(0, 0, 0, 0.32) !important;
}

/* Top Casino Header Marquee */
.cabo-header {
  background: linear-gradient(135deg, #022C22 0%, #064E3B 50%, #022C22 100%);
  border: 2px solid #F59E0B;
  border-radius: 18px;
  padding: 12px 20px;
  margin-bottom: 12px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.4), inset 0 0 18px rgba(245, 158, 11, 0.14);
}
.cabo-logo {
  font-family: 'Cinzel', serif !important;
  font-size: 1.75rem;
  font-weight: 900;
  letter-spacing: 0.14em;
  background: linear-gradient(180deg, #FEF08A 0%, #F59E0B 60%, #B45309 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  line-height: 1.05;
}
.cabo-sub {
  font-size: 0.78rem;
  color: #A7F3D0;
  font-weight: 600;
  margin-top: 2px;
}
.room-chip {
  background: radial-gradient(circle, #1E293B 0%, #0F172A 100%);
  border: 3px dashed #FBBF24;
  color: #FDE68A;
  padding: 7px 16px;
  border-radius: 999px;
  font-weight: 800;
  font-size: 0.92rem;
  letter-spacing: 0.1em;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.45);
}

/* Turn Status HUD */
.hud-bar {
  border-radius: 14px;
  padding: 11px 18px;
  font-weight: 800;
  font-size: 0.96rem;
  margin-bottom: 12px;
  text-align: center;
  letter-spacing: 0.02em;
  background: rgba(2, 44, 34, 0.85);
  border: 1.5px solid rgba(167, 243, 208, 0.35);
  color: #ECFDF5;
  box-shadow: 0 6px 18px rgba(0, 0, 0, 0.28);
}
.hud-bar.my-turn {
  background: linear-gradient(90deg, rgba(245, 158, 11, 0.25) 0%, rgba(16, 185, 129, 0.3) 50%, rgba(245, 158, 11, 0.25) 100%);
  border: 2px solid #FBBF24;
  color: #FEF08A;
  box-shadow: 0 0 20px rgba(251, 191, 36, 0.35);
}
.hud-bar.caho-alert {
  background: linear-gradient(90deg, #7F1D1D 0%, #B91C1C 50%, #7F1D1D 100%);
  border: 2px solid #FCA5A5;
  color: #FFFFFF;
  animation: pulseCabo 1.4s infinite;
}
@keyframes pulseCabo {
  0%, 100% { box-shadow: 0 0 12px rgba(239, 68, 68, 0.5); }
  50% { box-shadow: 0 0 26px rgba(252, 165, 165, 0.9); }
}

/* Opponent Seat Pods */
.seat-pod {
  background: rgba(2, 44, 34, 0.78);
  border: 1.5px solid rgba(167, 243, 208, 0.25);
  border-radius: 14px;
  padding: 9px 12px;
  text-align: center;
  margin-bottom: 8px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.28);
}
.seat-pod.active-seat {
  border: 2px solid #FBBF24;
  background: rgba(6, 95, 70, 0.95);
  box-shadow: 0 0 16px rgba(251, 191, 36, 0.35);
}
.mini-fan {
  display: flex;
  justify-content: center;
  gap: 4px;
  margin: 5px 0;
}
.mini-card {
  width: 16px;
  height: 23px;
  border-radius: 3px;
  background: linear-gradient(135deg, #1E1B4B, #4338CA);
  border: 1px solid #FBBF24;
  display: inline-block;
}

/* Realistic Playing Cards (Face Up & Royal Back) */
.play-card {
  position: relative;
  border-radius: 15px;
  padding: 12px 10px;
  min-height: 142px;
  background: linear-gradient(165deg, #FFFFFF 0%, #F8FAFC 75%, #F1F5F9 100%);
  border: 2px solid #E2E8F0;
  box-shadow: 0 10px 22px rgba(0, 0, 0, 0.42), inset 0 0 0 2px rgba(255, 255, 255, 0.9);
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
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
  font-size: 0.95rem;
  font-weight: 800;
  line-height: 1;
}
.corner-br {
  align-self: flex-end;
  font-size: 0.95rem;
  font-weight: 800;
  line-height: 1;
  transform: rotate(180deg);
}
.center-pip {
  font-size: 2.15rem;
  font-weight: 900;
  line-height: 1;
  margin: 2px 0;
}
.pts-pill {
  font-size: 0.7rem;
  font-weight: 800;
  padding: 2px 9px;
  border-radius: 999px;
  background: #0F172A;
  color: #FDE68A !important;
  letter-spacing: 0.03em;
}
.pwr-badge {
  font-size: 0.66rem;
  font-weight: 800;
  color: #4338CA !important;
  background: #EEF2FF;
  padding: 2px 7px;
  border-radius: 6px;
  margin-top: 2px;
}

/* Ornate Royal Card Back */
.card-back-royal {
  border-radius: 15px;
  padding: 12px 10px;
  min-height: 142px;
  background:
    radial-gradient(circle at center, #312E81 0%, #1E1B4B 70%, #0F172A 100%);
  border: 2.5px solid #F59E0B;
  box-shadow: 0 10px 22px rgba(0, 0, 0, 0.45), inset 0 0 0 4px rgba(251, 191, 36, 0.22);
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  margin-bottom: 8px;
  position: relative;
  overflow: hidden;
}
.card-back-inner {
  border: 1.5px dashed rgba(253, 230, 138, 0.65);
  border-radius: 10px;
  width: 100%;
  height: 114px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  background-image: repeating-linear-gradient(
    45deg,
    rgba(251, 191, 36, 0.06) 0px,
    rgba(251, 191, 36, 0.06) 6px,
    transparent 6px,
    transparent 12px
  );
}
.card-back-title {
  font-family: 'Cinzel', serif !important;
  font-size: 1.35rem;
  font-weight: 900;
  letter-spacing: 0.14em;
  color: #FDE68A !important;
  text-shadow: 0 2px 6px rgba(0, 0, 0, 0.6);
}
.card-slot-tag {
  font-size: 0.68rem;
  font-weight: 700;
  color: #A7F3D0 !important;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  margin-bottom: 4px;
}

/* Deck Stack Effect */
.deck-stack {
  box-shadow:
    0 3px 0 #1E1B4B,
    0 4px 0 #F59E0B,
    0 7px 0 #1E1B4B,
    0 8px 0 #F59E0B,
    0 14px 24px rgba(0, 0, 0, 0.55) !important;
}

/* Ticker Log */
.ticker-line {
  font-size: 0.8rem;
  color: #D1FAE5 !important;
  padding: 4px 8px;
  border-left: 2.5px solid #F59E0B;
  background: rgba(6, 78, 59, 0.45);
  border-radius: 0 6px 6px 0;
  margin-bottom: 5px;
}
</style>
"""


# --------------------------------------------------------------------------- #
# Shared Server-Wide Room Store + Automatic Inactive Room Cleanup
# --------------------------------------------------------------------------- #
ROOM_TTL_SECONDS = 3 * 3600  # Auto-delete rooms inactive for 3 hours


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
        "PEEK_OWN": "👁️ Peek 1 of your own cards",
        "SPY_OPP": "🕵️ Spy 1 opponent card",
        "BLIND_SWAP": "🔄 Blind Swap (yours ↔ opponent)",
        "KING_LOOK_SWAP": "👑 Black King: Spy & Optional Swap",
    }.get(power or "", "")


def render_card_html(
    card: dict,
    face_up: bool = True,
    slot_label: str = "",
    is_deck: bool = False,
) -> str:
    if not face_up:
        stack_cls = "deck-stack" if is_deck else ""
        sub_txt = slot_label if slot_label else "TAP TO INTERACT"
        return (
            f'<div class="card-back-royal {stack_cls}">'
            f'<div class="card-back-inner">'
            f'<div class="card-slot-tag">{sub_txt}</div>'
            f'<div class="card-back-title">CABO</div>'
            f'<div style="font-size:0.75rem;color:#FBBF24;margin-top:3px;">♠ ♥ ♦ ♣</div>'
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

    pwr = card_power(card)
    pwr_tag = f'<div class="pwr-badge">{power_label(pwr).split(":")[0]}</div>' if pwr else ""
    slot_badge = f'<span style="font-size:0.65rem;color:#64748B;font-weight:700;">{slot_label}</span>' if slot_label else ""

    return (
        f'<div class="play-card {cls}">'
        f'<div style="width:100%;display:flex;justify-content:space-between;align-items:center;">'
        f'<span class="corner-tl">{corner}</span>{slot_badge}'
        f'</div>'
        f'<div class="center-pip">{center}</div>'
        f'<div style="width:100%;display:flex;justify-content:space-between;align-items:center;">'
        f'<span class="pts-pill">{pts} PT{"S" if pts != 1 else ""}</span>'
        f'<span class="corner-br">{corner}</span>'
        f'</div>'
        f'{pwr_tag}'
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
    if len(room["logs"]) > 18:
        room["logs"] = room["logs"][-18:]
    touch_room(room)


def draw_from_deck(room: dict) -> dict:
    if not room["deck"]:
        if len(room["discard"]) > 1:
            top = room["discard"].pop()
            room["deck"] = room["discard"][:]
            random.shuffle(room["deck"])
            room["discard"] = [top]
            log_event(room, "♻️ Discard pile reshuffled back into the Draw Deck.")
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

    log_event(room, f"🎲 Round {room['round_num']} dealt! Peek at 2 of your cards.")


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
    log_event(room, f"👉 Turn passed to **{nxt}**.")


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


# --------------------------------------------------------------------------- #
# Lobby View (Create or Join a Room)
# --------------------------------------------------------------------------- #
def render_lobby() -> None:
    cleanup_stale_rooms()

    st.markdown(
        '<div class="cabo-header">'
        '<div><div class="cabo-logo">🃏 CABO</div>'
        '<div class="cabo-sub">Multiplayer Memory &amp; Bluffing Card Table · 2 to 6 Players</div></div>'
        '<div class="room-chip">ONLINE TABLE</div>'
        '</div>',
        unsafe_allow_html=True,
    )

    col_left, col_right = st.columns([1.15, 1.0], gap="large")

    with col_left:
        with st.container(border=True):
            st.subheader("🎰 Take a Seat at the Table")
            name = st.text_input(
                "Player Nickname",
                value=st.session_state["player_name"],
                placeholder="Enter your name...",
                max_chars=18,
            )

            tab_create, tab_join = st.tabs(["✨ Host New Table", "🚪 Join Friend's Table"])

            with tab_create:
                st.caption("Generates a 5-character Room Code to invite up to 5 friends.")
                if st.button("🎲 Create CABO Room", type="primary", use_container_width=True):
                    if not name.strip():
                        st.error("Enter your nickname first.")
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
                                "logs": [f"🎉 {name.strip()} opened CABO table {code}."],
                                "updated_at": time.time(),
                            }
                        st.session_state["player_name"] = name.strip()
                        st.session_state["room_code"] = code
                        st.query_params["room"] = code
                        st.rerun()

            with tab_join:
                default_code = st.session_state.get("prefill_room", "")
                join_code = st.text_input(
                    "5-Character Room Code",
                    value=default_code,
                    placeholder="e.g., K9P2A",
                    max_chars=6,
                ).strip().upper()

                if st.button("🔗 Join CABO Table", type="primary", use_container_width=True):
                    if not name.strip():
                        st.error("Enter your nickname first.")
                    else:
                        with LOCK:
                            cleanup_stale_rooms()
                            if not join_code or join_code not in ROOMS:
                                st.error("Room code not found or expired.")
                                return
                            room = ROOMS[join_code]
                            pid = st.session_state["player_id"]
                            existing = next((p for p in room["players"] if p["id"] == pid), None)
                            if existing:
                                existing["name"] = name.strip()
                            elif room["phase"] != "LOBBY":
                                st.error("Round already in progress. Wait for the next round or host a new table.")
                                return
                            elif len(room["players"]) >= 6:
                                st.error("Table is full (maximum 6 players).")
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
                                log_event(room, f"👋 **{name.strip()}** pulled up a chair!")
                            touch_room(room)

                        st.session_state["player_name"] = name.strip()
                        st.session_state["room_code"] = join_code
                        st.query_params["room"] = join_code
                        st.rerun()

    with col_right:
        with st.container(border=True):
            st.subheader("📜 How to Play CABO")
            st.markdown(
                """
                - **Objective:** Finish the round with the **lowest total points** in your 4-card hand.
                - **Opening Peek:** Everyone gets **4 face-down cards** and peeks at **any 2** once. Memorize their slots!
                - **Card Points:**
                  - **Joker / Red King (♥ ♦):** `0 pts`
                  - **Ace:** `1 pt` | **2–10:** face value | **J:** `11` | **Q:** `12` | **Black King (♠ ♣):** `13 pts`
                - **Power Cards (Discard after drawing from Deck):**
                  - **7 or 8:** Peek 1 of your own cards
                  - **9 or 10:** Spy 1 opponent's card
                  - **J or Q:** Blind Swap (1 of yours ↔ 1 opponent's)
                  - **Black King (♠ ♣):** Spy 1 opponent card + optional swap!
                - **Snap Match:** If your card matches the top discard rank, hit **⚡ Match** anytime to shed it!
                - **Call CABO:** On your turn, shout **📣 CABO!** when you have the lowest score—everyone else gets 1 last turn!
                """
            )


# --------------------------------------------------------------------------- #
# Live Synchronized Game Table (Auto-Refreshes Every 1.5 Seconds)
# --------------------------------------------------------------------------- #
@st.fragment(run_every=1.5)
def render_live_table(code: str, pid: str) -> None:
    with LOCK:
        cleanup_stale_rooms()
        room = ROOMS.get(code)
        if room is None:
            st.warning("This table closed after 3 hours of inactivity.")
            if st.button("Return to Lobby"):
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

        # Top Casino Marquee
        st.markdown(
            f'<div class="cabo-header">'
            f'<div><div class="cabo-logo">🃏 CABO · ROUND {max(1, room["round_num"])}</div>'
            f'<div class="cabo-sub">Seated: {len(room["players"])}/6 Players &nbsp;·&nbsp; Your Total Score: {me["total_score"]} pts</div></div>'
            f'<div class="room-chip">CODE: {code}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

        top_c1, top_c2 = st.columns([4.4, 1.0], vertical_alignment="center")
        top_c1.caption(f"Invite friends with your app link + Room Code **{code}**")
        if top_c2.button("🚪 Leave Table", use_container_width=True):
            room["players"] = [p for p in room["players"] if p["id"] != pid]
            if not room["players"]:
                ROOMS.pop(code, None)
            else:
                if room["host_id"] == pid:
                    room["host_id"] = room["players"][0]["id"]
                if room["turn_idx"] >= len(room["players"]):
                    room["turn_idx"] = 0
                log_event(room, f"🚶 **{me['name']}** left the table.")
            st.session_state["room_code"] = ""
            st.query_params.clear()
            st.rerun()

        # ---------------- PHASE 1: WAITING LOBBY ---------------- #
        if room["phase"] == "LOBBY":
            with st.container(border=True):
                st.subheader(f"🪑 Players at Table ({len(room['players'])} / 6)")
                seat_cols = st.columns(min(3, max(1, len(room["players"]))))
                for idx, p in enumerate(room["players"]):
                    crown = "👑 HOST" if p["id"] == room["host_id"] else "PLAYER"
                    you = " (YOU)" if p["id"] == pid else ""
                    with seat_cols[idx % 3]:
                        st.markdown(
                            f'<div class="seat-pod active-seat">'
                            f'<div style="font-size:0.7rem;color:#FBBF24;font-weight:800;">{crown}</div>'
                            f'<div style="font-size:1.05rem;font-weight:800;margin:2px 0;">{p["name"]}{you}</div>'
                            f'<div class="mini-fan"><span class="mini-card"></span><span class="mini-card"></span><span class="mini-card"></span><span class="mini-card"></span></div>'
                            f'</div>',
                            unsafe_allow_html=True,
                        )

                st.divider()
                if pid == room["host_id"]:
                    if len(room["players"]) < 2:
                        st.info("Waiting for at least 1 friend to join the table...")
                    if st.button(
                        "🎲 Deal Cards & Start CABO",
                        type="primary",
                        disabled=len(room["players"]) < 2,
                        use_container_width=True,
                    ):
                        start_round(room)
                        st.rerun()
                else:
                    st.info("Waiting for the table host to deal the cards...")
            return

        # ---------------- PHASE 2: INITIAL 2-CARD PEEK ---------------- #
        if room["phase"] == "PEEK_INITIAL":
            st.markdown(
                '<div class="hud-bar my-turn">👀 OPENING PEEK: Flip any 2 of your 4 cards to memorize them!</div>',
                unsafe_allow_html=True,
            )

            peeked = me["initial_peek_indices"]
            cols = st.columns(4)
            for i in range(4):
                with cols[i]:
                    is_shown = i in peeked
                    st.markdown(
                        render_card_html(me["hand"][i], face_up=is_shown, slot_label=f"Slot #{i + 1}"),
                        unsafe_allow_html=True,
                    )
                    if not me["initial_peek_done"] and not is_shown and len(peeked) < 2:
                        if st.button(f"👁️ Flip Slot #{i + 1}", key=f"init_peek_{i}", use_container_width=True):
                            peeked.append(i)
                            touch_room(room)
                            st.rerun()

            if len(peeked) == 2 and not me["initial_peek_done"]:
                if st.button("✅ Hide Cards & Ready Up!", type="primary", use_container_width=True):
                    me["initial_peek_done"] = True
                    log_event(room, f"✅ **{me['name']}** locked in their memory.")
                    if all(p["initial_peek_done"] for p in room["players"]):
                        room["phase"] = "PLAYING"
                        first_p = room["players"][room["turn_idx"]]["name"]
                        log_event(room, f"🔥 Cards locked! **{first_p}** takes the opening turn.")
                    st.rerun()
            elif me["initial_peek_done"]:
                waiting = [p["name"] for p in room["players"] if not p["initial_peek_done"]]
                st.info(f"Waiting for {', '.join(waiting)} to finish peeking...")
            return

        # ---------------- PHASE 3: ROUND OVER / SCOREBOARD ---------------- #
        if room["phase"] == "ROUND_OVER":
            st.markdown(
                '<div class="hud-bar caho-alert">🏆 ROUND OVER! All hands revealed on the felt.</div>',
                unsafe_allow_html=True,
            )

            ranked = sorted(room["players"], key=lambda x: x["total_score"])
            for rank_i, p in enumerate(ranked, start=1):
                with st.container(border=True):
                    medal = "🥇 " if rank_i == 1 else ("🥈 " if rank_i == 2 else ("🥉 " if rank_i == 3 else ""))
                    caller_badge = " 📣 (CALLED CABO)" if p["id"] == room["cabo_caller"] else ""
                    st.markdown(
                        f"### {medal}{p['name']}{caller_badge} — Round: **+{p['round_delta']} pts** | Match Total: **{p['total_score']} pts**"
                    )
                    hcols = st.columns(max(1, len(p["hand"])))
                    for idx, card in enumerate(p["hand"]):
                        hcols[idx].markdown(
                            render_card_html(card, face_up=True, slot_label=f"Slot #{idx + 1}"),
                            unsafe_allow_html=True,
                        )

            if pid == room["host_id"]:
                if st.button("🔄 Deal Next Round", type="primary", use_container_width=True):
                    start_round(room)
                    st.rerun()
            else:
                st.info("Waiting for the host to deal the next round...")
            return

        # ---------------- PHASE 4: ACTIVE GAMEPLAY ---------------- #
        cur_player = room["players"][room["turn_idx"]]
        is_my_turn = cur_player["id"] == pid

        if room["cabo_caller"] is not None:
            caller_n = next((p["name"] for p in room["players"] if p["id"] == room["cabo_caller"]), "")
            banner_cls = "caho-alert"
            banner_txt = f"🚨 CABO CALLED BY {caller_n.upper()}! Final turns left: {room['final_turns_left']} · Active: {cur_player['name']}"
        elif is_my_turn:
            banner_cls = "my-turn"
            banner_txt = f"⭐ YOUR TURN ({me['name'].upper()}) — Draw a card or shout CABO!"
        else:
            banner_cls = ""
            banner_txt = f"⏳ {cur_player['name']} is thinking..."

        st.markdown(f'<div class="hud-bar {banner_cls}">{banner_txt}</div>', unsafe_allow_html=True)

        # Opponents Around the Top of the Table
        opponents = [p for p in room["players"] if p["id"] != pid]
        if opponents:
            opp_cols = st.columns(len(opponents))
            for idx, opp in enumerate(opponents):
                with opp_cols[idx]:
                    active_cls = "active-seat" if opp["id"] == cur_player["id"] else ""
                    fan_html = "".join('<span class="mini-card"></span>' for _ in opp["hand"])
                    turn_dot = "🟡 TURN" if active_cls else f"{opp['total_score']} PTS"
                    st.markdown(
                        f'<div class="seat-pod {active_cls}">'
                        f'<div style="font-size:0.68rem;color:#FBBF24;font-weight:800;">{turn_dot}</div>'
                        f'<div style="font-size:0.95rem;font-weight:800;">{opp["name"]}</div>'
                        f'<div class="mini-fan">{fan_html}</div>'
                        f'</div>',
                        unsafe_allow_html=True,
                    )

        # Center Felt Table: Draw Deck + Discard Pile + Action Console
        mid_l, mid_c, mid_r = st.columns([1.0, 1.0, 2.25], gap="medium")

        with mid_l:
            st.markdown("<div style='text-align:center;font-weight:800;font-size:0.82rem;color:#FDE68A;margin-bottom:4px;'>DRAW DECK</div>", unsafe_allow_html=True)
            st.markdown(
                render_card_html({}, face_up=False, slot_label=f"{len(room['deck'])} LEFT", is_deck=True),
                unsafe_allow_html=True,
            )
            if is_my_turn and room["turn_stage"] == "CHOOSE_DRAW":
                if st.button("🃏 Draw Deck", type="primary", use_container_width=True):
                    c = draw_from_deck(room)
                    room["drawn_card"] = c
                    room["drawn_from"] = "DECK"
                    room["turn_stage"] = "HOLDING_DRAWN"
                    log_event(room, f"🃏 **{me['name']}** drew from the Deck.")
                    st.rerun()

        with mid_c:
            st.markdown("<div style='text-align:center;font-weight:800;font-size:0.82rem;color:#FDE68A;margin-bottom:4px;'>DISCARD PILE</div>", unsafe_allow_html=True)
            top_discard = room["discard"][-1] if room["discard"] else None
            if top_discard:
                st.markdown(
                    render_card_html(top_discard, face_up=True, slot_label="TOP"),
                    unsafe_allow_html=True,
                )
                if is_my_turn and room["turn_stage"] == "CHOOSE_DRAW":
                    if st.button("♻️ Take Discard", use_container_width=True):
                        c = room["discard"].pop()
                        room["drawn_card"] = c
                        room["drawn_from"] = "DISCARD"
                        room["turn_stage"] = "HOLDING_DRAWN"
                        log_event(room, f"♻️ **{me['name']}** took **{c['rank']}{c['suit']}** from Discard.")
                        st.rerun()

        with mid_r:
            with st.container(border=True):
                st.markdown("**🎯 Table Actions & Live Feed**")

                if is_my_turn and room["turn_stage"] == "CHOOSE_DRAW" and room["cabo_caller"] is None:
                    if st.button("📣 SHOUT CABO! (Trigger Final Round)", use_container_width=True):
                        room["cabo_caller"] = pid
                        room["final_turns_left"] = len(room["players"]) - 1
                        log_event(room, f"🚨 **{me['name']} shouted CABO!** Everyone else gets 1 final turn!")
                        room["turn_idx"] = (room["turn_idx"] + 1) % len(room["players"])
                        st.rerun()

                if is_my_turn and room["turn_stage"] == "HOLDING_DRAWN" and room["drawn_card"]:
                    dc = room["drawn_card"]
                    c_show, c_act = st.columns([1.0, 1.4], vertical_alignment="center")
                    with c_show:
                        st.markdown(render_card_html(dc, face_up=True, slot_label="IN HAND"), unsafe_allow_html=True)
                    with c_act:
                        st.caption("Swap with one of your face-down cards below, OR discard it:")
                        if room["drawn_from"] == "DECK":
                            pwr = card_power(dc)
                            btn_lbl = f"🗑️ Discard & Use Power" if pwr else "🗑️ Discard Card"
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
                    st.info(f"**Power Active:** {power_label(pwr)}")

                    if pwr == "PEEK_OWN":
                        if room["temp_peek"] is None:
                            p_slot = st.selectbox(
                                "Choose your card slot to peek:",
                                options=list(range(len(me["hand"]))),
                                format_func=lambda x: f"My Card #{x + 1}",
                            )
                            if st.button("👁️ Peek Card", type="primary", use_container_width=True):
                                room["temp_peek"] = {"target": "OWN", "slot": p_slot}
                                log_event(room, f"👁️ **{me['name']}** peeked at their own Card #{p_slot + 1}.")
                                st.rerun()
                        else:
                            s_idx = room["temp_peek"]["slot"]
                            st.markdown(
                                render_card_html(me["hand"][s_idx], face_up=True, slot_label=f"Your #{s_idx + 1}"),
                                unsafe_allow_html=True,
                            )
                            if st.button("✅ Done Peeking", type="primary", use_container_width=True):
                                finish_turn(room)
                                st.rerun()

                    elif pwr in ["SPY_OPP", "KING_LOOK_SWAP"]:
                        if room["temp_peek"] is None:
                            opp_map = {o["id"]: o for o in opponents}
                            target_id = st.selectbox(
                                "Opponent to spy on:",
                                options=list(opp_map.keys()),
                                format_func=lambda oid: opp_map[oid]["name"],
                            )
                            target_opp = opp_map[target_id]
                            o_slot = st.selectbox(
                                "Opponent's card slot:",
                                options=list(range(len(target_opp["hand"]))),
                                format_func=lambda x: f"{target_opp['name']}'s Card #{x + 1}",
                            )
                            if st.button("🕵️ Spy Card", type="primary", use_container_width=True):
                                room["temp_peek"] = {"target": "OPP", "opp_id": target_id, "slot": o_slot}
                                log_event(
                                    room,
                                    f"🕵️ **{me['name']}** spied on **{target_opp['name']}**'s Card #{o_slot + 1}.",
                                )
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
                                    "Swap with which of your cards?",
                                    options=list(range(len(me["hand"]))),
                                    format_func=lambda x: f"My Card #{x + 1}",
                                )
                                c_sw1, c_sw2 = st.columns(2)
                                if c_sw1.button("🔄 Swap Cards", type="primary", use_container_width=True):
                                    me["hand"][my_s], target_opp["hand"][o_slot] = (
                                        target_opp["hand"][o_slot],
                                        me["hand"][my_s],
                                    )
                                    log_event(
                                        room,
                                        f"👑 **{me['name']}** swapped Card #{my_s + 1} with **{target_opp['name']}**'s Card #{o_slot + 1}!",
                                    )
                                    finish_turn(room)
                                    st.rerun()
                                if c_sw2.button("⏭️ Skip Swap", use_container_width=True):
                                    finish_turn(room)
                                    st.rerun()
                            else:
                                if st.button("✅ Done Spying", type="primary", use_container_width=True):
                                    finish_turn(room)
                                    st.rerun()

                    elif pwr == "BLIND_SWAP":
                        opp_map = {o["id"]: o for o in opponents}
                        my_s = st.selectbox(
                            "Your card to give:",
                            options=list(range(len(me["hand"]))),
                            format_func=lambda x: f"My Card #{x + 1}",
                        )
                        target_id = st.selectbox(
                            "Opponent:",
                            options=list(opp_map.keys()),
                            format_func=lambda oid: opp_map[oid]["name"],
                        )
                        target_opp = opp_map[target_id]
                        o_slot = st.selectbox(
                            "Opponent's card to take:",
                            options=list(range(len(target_opp["hand"]))),
                            format_func=lambda x: f"{target_opp['name']}'s Card #{x + 1}",
                        )
                        c_b1, c_b2 = st.columns(2)
                        if c_b1.button("🔄 Blind Swap", type="primary", use_container_width=True):
                            me["hand"][my_s], target_opp["hand"][o_slot] = (
                                target_opp["hand"][o_slot],
                                me["hand"][my_s],
                            )
                            log_event(
                                room,
                                f"🔄 **{me['name']}** blind-swapped Card #{my_s + 1} with **{target_opp['name']}**'s Card #{o_slot + 1}!",
                            )
                            finish_turn(room)
                            st.rerun()
                        if c_b2.button("⏭️ Skip Power", use_container_width=True):
                            finish_turn(room)
                            st.rerun()

                # Live Table Ticker
                for entry in reversed(room["logs"][-4:]):
                    st.markdown(f'<div class="ticker-line">{entry}</div>', unsafe_allow_html=True)

        # ---------------- PLAYER'S OWN HAND ---------------- #
        st.markdown(
            f"<div style='text-align:center;font-weight:800;font-size:0.95rem;color:#FDE68A;margin:10px 0 6px 0;letter-spacing:0.06em;'>"
            f"🖐️ YOUR HAND ({me['name'].upper()}) · {len(me['hand'])} CARDS</div>",
            unsafe_allow_html=True,
        )
        hand_cols = st.columns(max(1, len(me["hand"])))
        for idx, card in enumerate(me["hand"]):
            with hand_cols[idx]:
                st.markdown(
                    render_card_html(card, face_up=False, slot_label=f"SLOT #{idx + 1}"),
                    unsafe_allow_html=True,
                )

                if is_my_turn and room["turn_stage"] == "HOLDING_DRAWN" and room["drawn_card"]:
                    if st.button(f"🔄 Swap Slot #{idx + 1}", key=f"swap_slot_{idx}", type="primary", use_container_width=True):
                        old_card = me["hand"][idx]
                        me["hand"][idx] = room["drawn_card"]
                        room["discard"].append(old_card)
                        log_event(
                            room,
                            f"🔄 **{me['name']}** swapped Slot #{idx + 1} and discarded **{old_card['rank']}{old_card['suit']}**.",
                        )
                        finish_turn(room)
                        st.rerun()

                elif top_discard and len(me["hand"]) > 1:
                    if st.button(f"⚡ Match #{idx + 1}", key=f"match_slot_{idx}", use_container_width=True):
                        chosen = me["hand"][idx]
                        if chosen["rank"] == top_discard["rank"]:
                            popped = me["hand"].pop(idx)
                            room["discard"].append(popped)
                            log_event(
                                room,
                                f"⚡ **SNAP MATCH!** **{me['name']}** matched **{popped['rank']}{popped['suit']}**!",
                            )
                        else:
                            penalty = draw_from_deck(room)
                            me["hand"].append(penalty)
                            log_event(
                                room,
                                f"❌ **Wrong Match!** **{me['name']}** flipped #{idx + 1} ({chosen['rank']}{chosen['suit']}) and drew a penalty card!",
                            )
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
