"""
CABO — Clean Breathable Mobile-First Multiplayer Card Game (2 to 6 Players)
Full-Viewport Balanced Phone Layout for Streamlit Community Cloud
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
# Clean, Uncongested Mobile Casino Felt Table CSS
# --------------------------------------------------------------------------- #
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@700;900&family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap');

html, body, .stApp, .stApp p, .stApp label, .stApp input,
.stApp [data-testid="stMarkdownContainer"] * {
  font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
}

.stApp {
  background: radial-gradient(circle at 50% 25%, #065F46 0%, #064E3B 50%, #022C22 100%) !important;
  color: #F8FAFC !important;
  overflow-x: hidden !important;
}

#MainMenu, footer, [data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stDecoration"] {
  display: none !important;
}

.block-container {
  padding: 0.65rem 0.75rem 0.9rem 0.75rem !important;
  max-width: 540px !important;
  margin: 0 auto !important;
}

/* Keep horizontal rows side-by-side with clean gaps */
div[data-testid="stHorizontalBlock"] {
  display: flex !important;
  flex-direction: row !important;
  flex-wrap: nowrap !important;
  gap: 0.55rem !important;
  align-items: center !important;
}
div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] {
  min-width: 0 !important;
  flex: 1 1 0% !important;
  width: auto !important;
}

/* Top bar proportional split: Brand+Code (68%) | ? (15%) | Exit (17%) */
.topbar-marker + div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"]:nth-child(1) {
  flex: 3.6 1 0% !important;
}
.topbar-marker + div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"]:nth-child(2) {
  flex: 0.8 1 0% !important;
}
.topbar-marker + div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"]:nth-child(3) {
  flex: 0.9 1 0% !important;
}

/* Breathable vertical spacing between sections */
div[data-testid="stVerticalBlock"] {
  gap: 0.68rem !important;
}
/* Tighter spacing inside individual card/button columns */
div[data-testid="stColumn"] > div[data-testid="stVerticalBlock"] {
  gap: 0.35rem !important;
}

.stMarkdown, .stCaption, label, h1, h2, h3, h4 {
  color: #F8FAFC !important;
}

/* Touch-Friendly Buttons */
.stButton > button, [data-testid="stPopover"] > button {
  border-radius: 10px !important;
  font-weight: 800 !important;
  font-size: 0.78rem !important;
  padding: 0.35rem 0.3rem !important;
  min-height: 2.25rem !important;
  height: auto !important;
  line-height: 1.1 !important;
  border: 1px solid rgba(255, 255, 255, 0.25) !important;
  background: rgba(6, 78, 59, 0.92) !important;
  color: #ECFDF5 !important;
  box-shadow: 0 3px 8px rgba(0, 0, 0, 0.28) !important;
  white-space: nowrap !important;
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

div[data-testid="stTextInput"] input,
div[data-baseweb="select"] > div {
  background: rgba(2, 44, 34, 0.92) !important;
  color: #FFFFFF !important;
  border: 1px solid rgba(251, 191, 36, 0.5) !important;
  border-radius: 9px !important;
  min-height: 2.2rem !important;
  font-size: 0.84rem !important;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
  background: rgba(2, 44, 34, 0.68) !important;
  border: 1px solid rgba(251, 191, 36, 0.35) !important;
  border-radius: 14px !important;
  padding: 0.75rem 0.8rem !important;
}

/* Clean Top Bar (Zero Text Overlap) */
.cabo-topbar {
  background: linear-gradient(135deg, #022C22 0%, #064E3B 50%, #022C22 100%);
  border: 1.5px solid #F59E0B;
  border-radius: 12px;
  padding: 8px 11px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 6px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.35);
}
.cabo-logo {
  font-family: 'Cinzel', serif !important;
  font-size: 0.95rem;
  font-weight: 900;
  letter-spacing: 0.04em;
  color: #FDE68A !important;
  white-space: nowrap;
}
.room-chip {
  background: #0F172A;
  border: 1.5px dashed #FBBF24;
  color: #FDE68A;
  padding: 2px 8px;
  border-radius: 999px;
  font-weight: 800;
  font-size: 0.7rem;
  letter-spacing: 0.06em;
  white-space: nowrap;
}

/* Turn & Latest Action HUD */
.hud-bar {
  border-radius: 12px;
  padding: 8px 12px;
  font-weight: 800;
  font-size: 0.84rem;
  text-align: center;
  background: rgba(2, 44, 34, 0.9);
  border: 1px solid rgba(167, 243, 208, 0.35);
  color: #ECFDF5;
  line-height: 1.35;
}
.hud-sub {
  font-size: 0.73rem;
  font-weight: 600;
  color: #A7F3D0;
  margin-top: 2px;
}
.hud-bar.my-turn {
  background: linear-gradient(90deg, rgba(245, 158, 11, 0.25), rgba(16, 185, 129, 0.32), rgba(245, 158, 11, 0.25));
  border: 1.5px solid #FBBF24;
  color: #FEF08A;
}
.hud-bar.caho-alert {
  background: linear-gradient(90deg, #7F1D1D, #B91C1C, #7F1D1D);
  border: 1.5px solid #FCA5A5;
  color: #FFFFFF;
}

/* Opponent Seat Pods */
.seat-pod {
  background: rgba(2, 44, 34, 0.85);
  border: 1px solid rgba(167, 243, 208, 0.28);
  border-radius: 11px;
  padding: 7px 8px;
  text-align: center;
}
.seat-pod.active-seat {
  border: 1.5px solid #FBBF24;
  background: rgba(6, 95, 70, 0.96);
  box-shadow: 0 0 12px rgba(251, 191, 36, 0.32);
}
.mini-fan {
  display: flex;
  justify-content: center;
  gap: 4px;
  margin-top: 4px;
}
.mini-card {
  width: 11px;
  height: 15px;
  border-radius: 2px;
  background: linear-gradient(135deg, #1E1B4B, #4338CA);
  border: 1px solid #FBBF24;
  display: inline-block;
}

/* Section Pill Headers (Never Clip Into Adjacent Cards) */
.section-pill {
  display: block;
  text-align: center;
  font-weight: 800;
  font-size: 0.7rem;
  color: #FDE68A;
  letter-spacing: 0.08em;
  padding: 2px 0;
  margin: 0;
  line-height: 1.2;
}

/* Well-Proportioned Playing Cards */
.play-card {
  border-radius: 13px;
  padding: 8px 9px;
  height: 116px;
  background: linear-gradient(165deg, #FFFFFF 0%, #F1F5F9 100%);
  border: 1.5px solid #E2E8F0;
  box-shadow: 0 5px 14px rgba(0, 0, 0, 0.38);
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  align-items: center;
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
  font-size: 0.82rem;
  font-weight: 800;
  line-height: 1;
}
.center-pip {
  font-size: 1.75rem;
  font-weight: 900;
  line-height: 1;
}
.pts-pill {
  font-size: 0.64rem;
  font-weight: 800;
  padding: 2px 8px;
  border-radius: 999px;
  background: #0F172A;
  color: #FDE68A !important;
}

/* Royal Card Back */
.card-back-royal {
  border-radius: 13px;
  padding: 7px;
  height: 116px;
  background: radial-gradient(circle at center, #312E81 0%, #1E1B4B 75%, #0F172A 100%);
  border: 1.5px solid #F59E0B;
  box-shadow: 0 5px 14px rgba(0, 0, 0, 0.4);
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
}
.card-back-inner {
  border: 1px dashed rgba(253, 230, 138, 0.65);
  border-radius: 9px;
  width: 100%;
  height: 98px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
}
.card-back-title {
  font-family: 'Cinzel', serif !important;
  font-size: 1.02rem;
  font-weight: 900;
  letter-spacing: 0.08em;
  color: #FDE68A !important;
}
.card-slot-tag {
  font-size: 0.64rem;
  font-weight: 700;
  color: #A7F3D0 !important;
  letter-spacing: 0.05em;
  margin-bottom: 3px;
}
.deck-stack {
  box-shadow: 0 2px 0 #1E1B4B, 0 3px 0 #F59E0B, 0 7px 14px rgba(0, 0, 0, 0.48) !important;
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
        sub_txt = slot_label if slot_label else "CARD"
        return (
            f'<div class="card-back-royal {stack_cls}">'
            f'<div class="card-back-inner">'
            f'<div class="card-slot-tag">{sub_txt}</div>'
            f'<div class="card-back-title">CABO</div>'
            f'<div style="font-size:0.65rem;color:#FBBF24;margin-top:3px;">♠ ♥ ♦ ♣</div>'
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

    slot_badge = f'<span style="font-size:0.6rem;color:#64748B;font-weight:700;">{slot_label}</span>' if slot_label else ""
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
            log_event(room, "♻️ Discard reshuffled into Deck.")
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

    if room.get("cabo_caller") is not None:
        room["final_turns_left"] -= 1
        if room["final_turns_left"] <= 0:
            end_round(room)
            return

    room["turn_idx"] = (room["turn_idx"] + 1) % len(room["players"])
    nxt = room["players"][room["turn_idx"]]["name"]
    log_event(room, f"👉 Turn passed to {nxt}")


def end_round(room: dict) -> None:
    room["phase"] = "ROUND_OVER"
    scores = []
    for p in room["players"]:
        hand_pts = sum(c["points"] for c in p["hand"])
        scores.append((p, hand_pts))

    min_pts = min(s for _, s in scores)
    caller_id = room.get("cabo_caller")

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
    log_event(room, f"🏁 Round {room['round_num']} ended! {caller_name} called CABO!")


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


def render_rules_popover(compact: bool = False) -> None:
    label = "❓" if compact else "❓ Rules"
    with st.popover(label, use_container_width=True):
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
# Lobby View
# --------------------------------------------------------------------------- #
def render_lobby() -> None:
    cleanup_stale_rooms()

    st.markdown(
        '<div class="cabo-topbar">'
        '<div class="cabo-logo">🃏 CABO · 2–6 PLAYERS</div>'
        '<div class="room-chip">ONLINE</div>'
        '</div>',
        unsafe_allow_html=True,
    )

    with st.container(border=True):
        c_name, c_rule = st.columns([3.0, 1.3], vertical_alignment="bottom")
        name = c_name.text_input(
            "Your Nickname",
            value=st.session_state["player_name"],
            placeholder="Enter nickname...",
            max_chars=16,
        )
        with c_rule:
            render_rules_popover(compact=False)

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
                                log_event(room, f"👋 {name.strip()} joined!")
                            touch_room(room)

                        st.session_state["player_name"] = name.strip()
                        st.session_state["room_code"] = join_code
                        st.query_params["room"] = join_code
                        st.rerun()


# --------------------------------------------------------------------------- #
# Live Synchronized Game Table (Breathable Mobile Layout)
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

        if "caho_caller" in room and "cabo_caller" not in room:
            room["cabo_caller"] = room.pop("caho_caller")

        me = next((p for p in room["players"] if p["id"] == pid), None)
        if me is None:
            st.session_state["room_code"] = ""
            st.query_params.clear()
            st.rerun()
            return

        # Clean Non-Overlapping Top Bar
        st.markdown('<div class="topbar-marker" style="display:none;"></div>', unsafe_allow_html=True)
        h1, h2, h3 = st.columns([3.6, 0.8, 0.9], vertical_alignment="center")
        with h1:
            st.markdown(
                f'<div class="cabo-topbar">'
                f'<div class="cabo-logo">🃏 CABO · R{max(1, room["round_num"])} · {me["total_score"]}p</div>'
                f'<div class="room-chip">{code}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )
        with h2:
            render_rules_popover(compact=True)
        with h3:
            if st.button("Exit", use_container_width=True):
                room["players"] = [p for p in room["players"] if p["id"] != pid]
                if not room["players"]:
                    ROOMS.pop(code, None)
                else:
                    if room["host_id"] == pid:
                        room["host_id"] = room["players"][0]["id"]
                    if room["turn_idx"] >= len(room["players"]):
                        room["turn_idx"] = 0
                    log_event(room, f"🚶 {me['name']} left.")
                st.session_state["room_code"] = ""
                st.query_params.clear()
                st.rerun()

        # ---------------- PHASE 1: WAITING LOBBY ---------------- #
        if room["phase"] == "LOBBY":
            with st.container(border=True):
                st.markdown(f"**🪑 Table Lobby ({len(room['players'])}/6) — Share Code: `{code}`**")
                seat_cols = st.columns(len(room["players"]))
                for idx, p in enumerate(room["players"]):
                    crown = "👑" if p["id"] == room["host_id"] else "🪑"
                    you = "*" if p["id"] == pid else ""
                    with seat_cols[idx]:
                        st.markdown(
                            f'<div class="seat-pod active-seat">'
                            f'<div style="font-size:0.8rem;font-weight:800;">{crown} {p["name"]}{you}</div>'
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
                '<div class="hud-bar my-turn">👀 OPENING PEEK<div class="hud-sub">Tap any 2 cards below to memorize them</div></div>',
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
                    log_event(room, f"✅ {me['name']} ready.")
                    if all(p["initial_peek_done"] for p in room["players"]):
                        room["phase"] = "PLAYING"
                        first_p = room["players"][room["turn_idx"]]["name"]
                        log_event(room, f"🔥 {first_p} goes first!")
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

            caller_id = room.get("cabo_caller")
            ranked = sorted(room["players"], key=lambda x: x["total_score"])
            for rank_i, p in enumerate(ranked, start=1):
                medal = "🥇" if rank_i == 1 else ("🥈" if rank_i == 2 else ("🥉" if rank_i == 3 else f"#{rank_i}"))
                caller_badge = " 📣CABO" if p["id"] == caller_id else ""
                cards_str = " ".join(f"[{c['rank']}{c['suit']}:{c['points']}]" for c in p["hand"])
                st.markdown(
                    f'<div class="hud-bar" style="text-align:left;">'
                    f'{medal} <b>{p["name"]}{caller_badge}</b> · +{p["round_delta"]}p (Total: <b>{p["total_score"]}p</b>)'
                    f'<div class="hud-sub">{cards_str}</div>'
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

        # ---------------- PHASE 4: ACTIVE BREATHABLE GAMEPLAY ---------------- #
        cur_player = room["players"][room["turn_idx"]]
        is_my_turn = cur_player["id"] == pid
        caller_id = room.get("cabo_caller")
        latest_log = room["logs"][-1].replace("**", "") if room["logs"] else ""

        if caller_id is not None:
            caller_n = next((p["name"] for p in room["players"] if p["id"] == caller_id), "")
            banner_cls = "caho-alert"
            banner_txt = f"🚨 CABO BY {caller_n.upper()}! ({room['final_turns_left']} left) · Turn: {cur_player['name']}"
        elif is_my_turn:
            banner_cls = "my-turn"
            banner_txt = f"⭐ YOUR TURN ({me['name'].upper()})"
        else:
            banner_cls = ""
            banner_txt = f"⏳ {cur_player['name']}'s turn..."

        st.markdown(
            f'<div class="hud-bar {banner_cls}">'
            f'<div>{banner_txt}</div>'
            f'<div class="hud-sub">{latest_log}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

        # Opponents Strip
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
                        f'<div style="font-size:0.78rem;font-weight:800;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">{turn_dot} {opp["name"]}</div>'
                        f'<div class="mini-fan">{fan_html}</div>'
                        f'</div>',
                        unsafe_allow_html=True,
                    )

        # Center Table: Draw Deck (50%) + Discard Pile (50%)
        top_discard = room["discard"][-1] if room["discard"] else None
        mid_l, mid_r = st.columns(2)

        with mid_l:
            st.markdown(f"<div class='section-pill'>DRAW DECK ({len(room['deck'])})</div>", unsafe_allow_html=True)
            st.markdown(
                render_card_html({}, face_up=False, slot_label="DECK", is_deck=True),
                unsafe_allow_html=True,
            )
            if is_my_turn and room["turn_stage"] == "CHOOSE_DRAW":
                if st.button("🃏 Draw Deck", type="primary", use_container_width=True):
                    c = draw_from_deck(room)
                    room["drawn_card"] = c
                    room["drawn_from"] = "DECK"
                    room["turn_stage"] = "HOLDING_DRAWN"
                    log_event(room, f"🃏 {me['name']} drew from Deck.")
                    st.rerun()

        with mid_r:
            st.markdown("<div class='section-pill'>DISCARD PILE</div>", unsafe_allow_html=True)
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
                        log_event(room, f"♻️ {me['name']} took {c['rank']}{c['suit']}.")
                        st.rerun()

        # Contextual Turn Action Bar
        if is_my_turn and room["turn_stage"] == "CHOOSE_DRAW" and caller_id is None:
            if st.button("📣 SHOUT CABO! (End Round)", use_container_width=True):
                room["cabo_caller"] = pid
                room["final_turns_left"] = len(room["players"]) - 1
                log_event(room, f"🚨 {me['name']} shouted CABO!")
                room["turn_idx"] = (room["turn_idx"] + 1) % len(room["players"])
                st.rerun()

        elif is_my_turn and room["turn_stage"] == "HOLDING_DRAWN" and room["drawn_card"]:
            dc = room["drawn_card"]
            with st.container(border=True):
                c_show, c_act = st.columns([0.9, 1.5], vertical_alignment="center")
                with c_show:
                    st.markdown(render_card_html(dc, face_up=True, slot_label="HELD"), unsafe_allow_html=True)
                with c_act:
                    st.caption("Tap **🔄 #1–#4** below to swap, or discard:")
                    if room["drawn_from"] == "DECK":
                        pwr = card_power(dc)
                        btn_lbl = f"🗑️ Discard & {power_label(pwr)}" if pwr else "🗑️ Discard Card"
                        if st.button(btn_lbl, type="primary", use_container_width=True):
                            room["discard"].append(dc)
                            log_event(room, f"🗑️ {me['name']} discarded {dc['rank']}{dc['suit']}.")
                            if pwr:
                                room["active_power"] = pwr
                                room["turn_stage"] = "USING_POWER"
                                st.rerun()
                            else:
                                finish_turn(room)
                                st.rerun()

        elif is_my_turn and room["turn_stage"] == "USING_POWER":
            pwr = room["active_power"]
            with st.container(border=True):
                st.caption(f"**Power Active:** {power_label(pwr)}")

                if pwr == "PEEK_OWN":
                    if room["temp_peek"] is None:
                        p_cols = st.columns(len(me["hand"]))
                        for i in range(len(me["hand"])):
                            if p_cols[i].button(f"👁️ #{i + 1}", key=f"pwr_own_{i}", type="primary", use_container_width=True):
                                room["temp_peek"] = {"target": "OWN", "slot": i}
                                log_event(room, f"👁️ {me['name']} peeked own #{i + 1}.")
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
                        s1, s2 = st.columns(2)
                        target_id = s1.selectbox(
                            "Opponent",
                            options=list(opp_map.keys()),
                            format_func=lambda oid: opp_map[oid]["name"],
                            label_visibility="collapsed",
                        )
                        target_opp = opp_map[target_id]
                        o_slot = s2.selectbox(
                            "Card Slot",
                            options=list(range(len(target_opp["hand"]))),
                            format_func=lambda x: f"Card #{x + 1}",
                            label_visibility="collapsed",
                        )
                        if st.button("🕵️ Spy Card", type="primary", use_container_width=True):
                            room["temp_peek"] = {"target": "OPP", "opp_id": target_id, "slot": o_slot}
                            log_event(room, f"🕵️ {me['name']} spied {target_opp['name']} #{o_slot + 1}.")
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
                                "Swap with your card",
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
                                log_event(room, f"👑 {me['name']} swapped #{my_s + 1} ↔ {target_opp['name']} #{o_slot + 1}!")
                                finish_turn(room)
                                st.rerun()
                            if c_sw2.button("⏭️ Skip", use_container_width=True):
                                finish_turn(room)
                                st.rerun()
                        else:
                            if st.button("✅ Done Spying", type="primary", use_container_width=True):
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
                        log_event(room, f"🔄 {me['name']} swapped #{my_s + 1} ↔ {target_opp['name']} #{o_slot + 1}!")
                        finish_turn(room)
                        st.rerun()
                    if c_b2.button("⏭️ Skip", use_container_width=True):
                        finish_turn(room)
                        st.rerun()

        # ---------------- PLAYER'S OWN HAND (SPACIOUS 4-CARD ROW) ---------------- #
        st.markdown("<div class='section-pill'>YOUR HAND</div>", unsafe_allow_html=True)
        hand_cols = st.columns(max(1, len(me["hand"])))
        for idx, card in enumerate(me["hand"]):
            with hand_cols[idx]:
                st.markdown(
                    render_card_html(card, face_up=False, slot_label=f"#{idx + 1}"),
                    unsafe_allow_html=True,
                )

                if is_my_turn and room["turn_stage"] == "HOLDING_DRAWN" and room["drawn_card"]:
                    if st.button(f"🔄 #{idx + 1}", key=f"swap_slot_{idx}", type="primary", use_container_width=True):
                        old_card = me["hand"][idx]
                        me["hand"][idx] = room["drawn_card"]
                        room["discard"].append(old_card)
                        log_event(room, f"🔄 {me['name']} swapped #{idx + 1} → {old_card['rank']}{old_card['suit']}.")
                        finish_turn(room)
                        st.rerun()

                elif top_discard and len(me["hand"]) > 1:
                    if st.button(f"⚡ #{idx + 1}", key=f"match_slot_{idx}", use_container_width=True):
                        chosen = me["hand"][idx]
                        if chosen["rank"] == top_discard["rank"]:
                            popped = me["hand"].pop(idx)
                            room["discard"].append(popped)
                            log_event(room, f"⚡ SNAP! {me['name']} matched {popped['rank']}{popped['suit']}!")
                        else:
                            penalty = draw_from_deck(room)
                            me["hand"].append(penalty)
                            log_event(room, f"❌ Miss! {me['name']} drew penalty (+1 card).")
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
