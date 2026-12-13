"""
CAHO — Real-Time Online Multiplayer Card Game (2 to 6 Players)
Built for Streamlit Community Cloud with Automatic Inactive Room Cleanup
"""
from __future__ import annotations

import random
import string
import threading
import time
import streamlit as st

st.set_page_config(
    page_title="CAHO Online | Multiplayer Card Game",
    page_icon="🃏",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# --------------------------------------------------------------------------- #
# Styling
# --------------------------------------------------------------------------- #
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap');

html, body, .stApp, .stApp p, .stApp label, .stApp button, .stApp input,
.stApp h1, .stApp h2, .stApp h3, .stApp [data-testid="stMarkdownContainer"] * {
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
}

#MainMenu, footer, [data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stDecoration"] {
  display: none !important;
}

.block-container {
  padding: 0.9rem 1.2rem 2rem 1.2rem !important;
  max-width: 1080px !important;
}

.caho-banner {
  background: linear-gradient(135deg, #1E1B4B 0%, #312E81 55%, #4338CA 100%);
  color: #FFFFFF;
  border-radius: 16px;
  padding: 14px 20px;
  margin-bottom: 14px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  box-shadow: 0 10px 25px rgba(49, 46, 129, 0.22);
}
.caho-title {
  font-size: 1.45rem;
  font-weight: 800;
  letter-spacing: 0.04em;
}
.caho-sub {
  font-size: 0.82rem;
  color: #C7D2FE;
}
.room-pill {
  background: rgba(255, 255, 255, 0.16);
  border: 1px solid rgba(255, 255, 255, 0.3);
  padding: 6px 14px;
  border-radius: 999px;
  font-weight: 700;
  font-size: 0.92rem;
  letter-spacing: 0.08em;
}

.card-face {
  border-radius: 14px;
  padding: 14px 10px;
  text-align: center;
  border: 2px solid #E2E8F0;
  background: #FFFFFF;
  box-shadow: 0 4px 12px rgba(15, 23, 42, 0.07);
  min-height: 112px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
}
.card-face.red {
  color: #DC2626;
  border-color: #FECACA;
  background: linear-gradient(180deg, #FFFFFF 0%, #FFF5F5 100%);
}
.card-face.black {
  color: #0F172A;
  border-color: #CBD5E1;
  background: linear-gradient(180deg, #FFFFFF 0%, #F8FAFC 100%);
}
.card-face.joker {
  color: #7C3AED;
  border-color: #DDD6FE;
  background: linear-gradient(180deg, #FFFFFF 0%, #F5F3FF 100%);
}
.card-back {
  border-radius: 14px;
  padding: 14px 10px;
  text-align: center;
  border: 2px solid #4338CA;
  background: repeating-linear-gradient(
    45deg,
    #312E81,
    #312E81 8px,
    #3730A3 8px,
    #3730A3 16px
  );
  color: #E0E7FF;
  min-height: 112px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  box-shadow: 0 4px 12px rgba(49, 46, 129, 0.22);
}
.card-rank {
  font-size: 1.55rem;
  font-weight: 800;
  line-height: 1.1;
}
.card-pts {
  font-size: 0.72rem;
  font-weight: 700;
  margin-top: 4px;
  padding: 2px 8px;
  border-radius: 999px;
  background: rgba(15, 23, 42, 0.06);
}
.card-power {
  font-size: 0.68rem;
  font-weight: 700;
  color: #4338CA;
  margin-top: 4px;
}

.turn-banner {
  border-radius: 12px;
  padding: 10px 16px;
  font-weight: 700;
  font-size: 0.95rem;
  margin-bottom: 12px;
  border: 1px solid #C7D2FE;
  background: #EEF2FF;
  color: #312E81;
}
.turn-banner.my-turn {
  background: #ECFDF5;
  border-color: #6EE7B7;
  color: #065F46;
}
.turn-banner.caho-alert {
  background: #FEF2F2;
  border-color: #FCA5A5;
  color: #991B1B;
}

.opp-box {
  border: 1px solid #E2E8F0;
  border-radius: 12px;
  padding: 10px 12px;
  background: #FFFFFF;
  margin-bottom: 8px;
}
.opp-box.active {
  border: 2px solid #10B981;
  background: #F0FDF4;
}
</style>
"""


# --------------------------------------------------------------------------- #
# Shared Server-Wide Room Store + Automatic Inactive Room Cleanup
# --------------------------------------------------------------------------- #
ROOM_TTL_SECONDS = 3 * 3600  # Automatically purge rooms inactive for 3 hours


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
    """Removes empty rooms or rooms with no activity for longer than ROOM_TTL_SECONDS."""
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
# Deck & Caho Rules Helpers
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
    # Two 0-point Jokers (standard 54-card deck)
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


def render_card_html(card: dict, face_up: bool = True, slot_label: str = "") -> str:
    if not face_up:
        return (
            f'<div class="card-back">'
            f'<div style="font-size:0.72rem;opacity:0.85;margin-bottom:4px;">{slot_label}</div>'
            f'<div style="font-size:1.45rem;font-weight:800;">CAHO</div>'
            f'<div style="font-size:0.68rem;opacity:0.8;">Face Down</div>'
            f'</div>'
        )
    rank = card["rank"]
    suit = card["suit"]
    pts = card["points"]
    if rank == "JOKER":
        cls = "joker"
        title = "★ JOKER"
    elif suit in ["♥", "♦"]:
        cls = "red"
        title = f"{rank}{suit}"
    else:
        cls = "black"
        title = f"{rank}{suit}"

    pwr = card_power(card)
    pwr_tag = f'<div class="card-power">{power_label(pwr).split(":")[0]}</div>' if pwr else ""
    slot_hdr = f'<div style="font-size:0.68rem;color:#64748B;margin-bottom:2px;">{slot_label}</div>' if slot_label else ""
    return (
        f'<div class="card-face {cls}">'
        f'{slot_hdr}'
        f'<div class="card-rank">{title}</div>'
        f'<div class="card-pts">{pts} pt{"s" if pts != 1 else ""}</div>'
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
            log_event(room, "♻️ Discard pile reshuffled into Draw Deck.")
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
    room["caho_caller"] = None
    room["final_turns_left"] = 0
    room["round_num"] = room.get("round_num", 0) + 1
    room["logs"] = []

    for p in room["players"]:
        p["hand"] = [deck.pop() for _ in range(4)]
        p["initial_peek_done"] = False
        p["initial_peek_indices"] = []

    log_event(room, f"🎲 Round {room['round_num']} started! Everyone peek at 2 of your own cards.")


def finish_turn(room: dict) -> None:
    room["drawn_card"] = None
    room["drawn_from"] = None
    room["active_power"] = None
    room["temp_peek"] = None
    room["turn_stage"] = "CHOOSE_DRAW"

    if room["caho_caller"] is not None:
        room["final_turns_left"] -= 1
        if room["final_turns_left"] <= 0:
            end_round(room)
            return

    room["turn_idx"] = (room["turn_idx"] + 1) % len(room["players"])
    nxt = room["players"][room["turn_idx"]]["name"]
    log_event(room, f"👉 It is now **{nxt}**'s turn.")


def end_round(room: dict) -> None:
    room["phase"] = "ROUND_OVER"
    scores = []
    for p in room["players"]:
        hand_pts = sum(c["points"] for c in p["hand"])
        scores.append((p, hand_pts))

    min_pts = min(s for _, s in scores)
    caller_id = room["caho_caller"]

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
    log_event(room, f"🏁 Round {room['round_num']} finished! **{caller_name}** called CAHO!")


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
        '<div class="caho-banner">'
        '<div><div class="caho-title">🃏 CAHO ONLINE</div>'
        '<div class="caho-sub">Real-Time Multiplayer Memory &amp; Deduction Card Game (2–6 Players)</div></div>'
        '<div class="room-pill">FREE MULTIPLAYER</div>'
        '</div>',
        unsafe_allow_html=True,
    )

    col_left, col_right = st.columns([1.15, 1.0], gap="large")

    with col_left:
        with st.container(border=True):
            st.subheader("🎮 Play With Friends")
            name = st.text_input(
                "Your Nickname",
                value=st.session_state["player_name"],
                placeholder="e.g., Rohit, Kabir, Ananya...",
                max_chars=18,
            )

            tab_create, tab_join = st.tabs(["✨ Create New Room", "🚪 Join Friend's Room"])

            with tab_create:
                st.caption("Creates a private 5-letter room code you can share on WhatsApp/Discord.")
                if st.button("🚀 Create Room", type="primary", use_container_width=True):
                    if not name.strip():
                        st.error("Please enter your nickname first.")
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
                                "caho_caller": None,
                                "final_turns_left": 0,
                                "logs": [f"🎉 {name.strip()} created room {code}."],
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
                    placeholder="e.g., A7K9P",
                    max_chars=6,
                ).strip().upper()

                if st.button("🔗 Join Room", type="primary", use_container_width=True):
                    if not name.strip():
                        st.error("Please enter your nickname first.")
                    else:
                        with LOCK:
                            cleanup_stale_rooms()
                            if not join_code or join_code not in ROOMS:
                                st.error("Room code not found or expired. Ask your friend to verify the 5-letter code.")
                                return
                            room = ROOMS[join_code]
                            pid = st.session_state["player_id"]
                            existing = next((p for p in room["players"] if p["id"] == pid), None)
                            if existing:
                                existing["name"] = name.strip()
                            elif room["phase"] != "LOBBY":
                                st.error("This game round has already started. Wait for the next round or create a new room.")
                                return
                            elif len(room["players"]) >= 6:
                                st.error("Room is full (maximum 6 players).")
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
                                log_event(room, f"👋 **{name.strip()}** joined the table!")
                            touch_room(room)

                        st.session_state["player_name"] = name.strip()
                        st.session_state["room_code"] = join_code
                        st.query_params["room"] = join_code
                        st.rerun()

    with col_right:
        with st.container(border=True):
            st.subheader("📜 Quick Caho Rules")
            st.markdown(
                """
                - **Goal:** Finish the round with the **lowest total card points**.
                - **Setup:** Each player gets **4 face-down cards** and peeks at **any 2** at the start.
                - **Card Values:**
                  - **Joker / Red King (♥ ♦):** `0 pts`
                  - **Ace:** `1 pt` | **2–10:** face value | **J:** `11` | **Q:** `12` | **Black King (♠ ♣):** `13 pts`
                - **Action Cards (when drawn from Deck & discarded):**
                  - **7 or 8:** Peek 1 of your own cards
                  - **9 or 10:** Spy 1 opponent's card
                  - **J or Q:** Blind Swap (1 of yours ↔ 1 opponent's)
                  - **Black King (♠ ♣):** Spy 1 opponent card, then optionally swap!
                - **Matching Discard:** If your face-down card matches the top discard rank, slap **Match Discard** anytime! (Wrong guess gives you a penalty card).
                - **Calling CAHO:** On your turn, call **CAHO!** if you think you have the lowest score. Everyone else gets 1 final turn!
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
            st.warning("This room expired after 3 hours of inactivity.")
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

        # Top Banner
        st.markdown(
            f'<div class="caho-banner">'
            f'<div><div class="caho-title">🃏 CAHO — Round {max(1, room["round_num"])}</div>'
            f'<div class="caho-sub">Players: {len(room["players"])}/6 &nbsp;·&nbsp; Share Room Code with friends to join</div></div>'
            f'<div class="room-pill">ROOM: {code}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

        top_c1, top_c2 = st.columns([4.2, 1.0], vertical_alignment="center")
        top_c1.caption(f"Share this link with friends and tell them to enter Room Code **{code}**.")
        if top_c2.button("🚪 Leave Room", use_container_width=True):
            room["players"] = [p for p in room["players"] if p["id"] != pid]
            if not room["players"]:
                ROOMS.pop(code, None)
            else:
                if room["host_id"] == pid:
                    room["host_id"] = room["players"][0]["id"]
                if room["turn_idx"] >= len(room["players"]):
                    room["turn_idx"] = 0
                log_event(room, f"🚶 **{me['name']}** left the room.")
            st.session_state["room_code"] = ""
            st.query_params.clear()
            st.rerun()

        # ---------------- PHASE 1: WAITING LOBBY ---------------- #
        if room["phase"] == "LOBBY":
            with st.container(border=True):
                st.subheader(f"🛋️ Waiting Room ({len(room['players'])} / 6 Players)")
                for idx, p in enumerate(room["players"], start=1):
                    crown = " 👑 (Host)" if p["id"] == room["host_id"] else ""
                    you = " — **You**" if p["id"] == pid else ""
                    st.markdown(f"**{idx}. {p['name']}**{crown}{you}")

                st.divider()
                if pid == room["host_id"]:
                    if len(room["players"]) < 2:
                        st.info("Waiting for at least 1 more friend to join before starting...")
                    if st.button(
                        "▶️ Start Game Now",
                        type="primary",
                        disabled=len(room["players"]) < 2,
                        use_container_width=True,
                    ):
                        start_round(room)
                        st.rerun()
                else:
                    st.info("Waiting for the room host to start the game...")
            return

        # ---------------- PHASE 2: INITIAL 2-CARD PEEK ---------------- #
        if room["phase"] == "PEEK_INITIAL":
            st.markdown(
                '<div class="turn-banner my-turn">👀 Initial Peek Phase: Tap any 2 of your 4 cards to memorize them!</div>',
                unsafe_allow_html=True,
            )

            peeked = me["initial_peek_indices"]
            cols = st.columns(4)
            for i in range(4):
                with cols[i]:
                    is_shown = i in peeked
                    st.markdown(
                        render_card_html(me["hand"][i], face_up=is_shown, slot_label=f"Card #{i + 1}"),
                        unsafe_allow_html=True,
                    )
                    if not me["initial_peek_done"] and not is_shown and len(peeked) < 2:
                        if st.button(f"👁️ Peek #{i + 1}", key=f"init_peek_{i}", use_container_width=True):
                            peeked.append(i)
                            touch_room(room)
                            st.rerun()

            if len(peeked) == 2 and not me["initial_peek_done"]:
                if st.button("✅ I Memorized My 2 Cards — Ready!", type="primary", use_container_width=True):
                    me["initial_peek_done"] = True
                    log_event(room, f"✅ **{me['name']}** finished peeking.")
                    if all(p["initial_peek_done"] for p in room["players"]):
                        room["phase"] = "PLAYING"
                        first_p = room["players"][room["turn_idx"]]["name"]
                        log_event(room, f"🔥 All players ready! **{first_p}** goes first.")
                    st.rerun()
            elif me["initial_peek_done"]:
                waiting = [p["name"] for p in room["players"] if not p["initial_peek_done"]]
                st.info(f"Waiting for {', '.join(waiting)} to finish peeking...")
            return

        # ---------------- PHASE 3: ROUND OVER / SCOREBOARD ---------------- #
        if room["phase"] == "ROUND_OVER":
            st.markdown(
                '<div class="turn-banner caho-alert">🏁 Round Over! All hands revealed below.</div>',
                unsafe_allow_html=True,
            )

            ranked = sorted(room["players"], key=lambda x: x["total_score"])
            for p in ranked:
                with st.container(border=True):
                    caller_badge = " 📣 (Called CAHO)" if p["id"] == room["caho_caller"] else ""
                    st.markdown(
                        f"### {p['name']}{caller_badge} — Round: **+{p['round_delta']} pts** | Total: **{p['total_score']} pts**"
                    )
                    hcols = st.columns(4)
                    for idx, card in enumerate(p["hand"]):
                        hcols[idx].markdown(
                            render_card_html(card, face_up=True, slot_label=f"Card #{idx + 1}"),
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

        if room["caho_caller"] is not None:
            caller_n = next((p["name"] for p in room["players"] if p["id"] == room["caho_caller"]), "")
            banner_cls = "caho-alert"
            banner_txt = f"🚨 CAHO CALLED by {caller_n}! Final turns remaining: {room['final_turns_left']} — Active Turn: {cur_player['name']}"
        elif is_my_turn:
            banner_cls = "my-turn"
            banner_txt = f"🟢 YOUR TURN ({me['name']})! Draw a card or call CAHO."
        else:
            banner_cls = ""
            banner_txt = f"⏳ Waiting for {cur_player['name']} to play..."

        st.markdown(f'<div class="turn-banner {banner_cls}">{banner_txt}</div>', unsafe_allow_html=True)

        # Opponents Strip
        opponents = [p for p in room["players"] if p["id"] != pid]
        if opponents:
            opp_cols = st.columns(len(opponents))
            for idx, opp in enumerate(opponents):
                with opp_cols[idx]:
                    active_cls = "active" if opp["id"] == cur_player["id"] else ""
                    st.markdown(
                        f'<div class="opp-box {active_cls}">'
                        f'<b>{opp["name"]}</b> {"🟢" if active_cls else ""}<br>'
                        f'<span style="font-size:0.78rem;color:#64748B;">Cards: {len(opp["hand"])} · Total Score: {opp["total_score"]}</span>'
                        f'</div>',
                        unsafe_allow_html=True,
                    )

        # Center Table: Draw Deck + Discard Pile + Action Box
        mid_l, mid_c, mid_r = st.columns([1.0, 1.0, 2.2], gap="medium")

        with mid_l:
            st.markdown("**Draw Deck**")
            st.markdown(
                render_card_html({}, face_up=False, slot_label=f"{len(room['deck'])} cards left"),
                unsafe_allow_html=True,
            )
            if is_my_turn and room["turn_stage"] == "CHOOSE_DRAW":
                if st.button("🃏 Draw from Deck", type="primary", use_container_width=True):
                    c = draw_from_deck(room)
                    room["drawn_card"] = c
                    room["drawn_from"] = "DECK"
                    room["turn_stage"] = "HOLDING_DRAWN"
                    log_event(room, f"🃏 **{me['name']}** drew a card from the Deck.")
                    st.rerun()

        with mid_c:
            st.markdown("**Discard Pile**")
            top_discard = room["discard"][-1] if room["discard"] else None
            if top_discard:
                st.markdown(
                    render_card_html(top_discard, face_up=True, slot_label="Top Discard"),
                    unsafe_allow_html=True,
                )
                if is_my_turn and room["turn_stage"] == "CHOOSE_DRAW":
                    if st.button("♻️ Take Discard", use_container_width=True):
                        c = room["discard"].pop()
                        room["drawn_card"] = c
                        room["drawn_from"] = "DISCARD"
                        room["turn_stage"] = "HOLDING_DRAWN"
                        log_event(room, f"♻️ **{me['name']}** picked up **{c['rank']}{c['suit']}** from Discard.")
                        st.rerun()

        with mid_r:
            with st.container(border=True):
                st.markdown("**🎯 Turn Controls & Live Feed**")

                if is_my_turn and room["turn_stage"] == "CHOOSE_DRAW" and room["caho_caller"] is None:
                    if st.button("📣 CALL CAHO! (End Round)", use_container_width=True):
                        room["caho_caller"] = pid
                        room["final_turns_left"] = len(room["players"]) - 1
                        log_event(room, f"🚨 **{me['name']} called CAHO!** Everyone else gets 1 final turn!")
                        room["turn_idx"] = (room["turn_idx"] + 1) % len(room["players"])
                        st.rerun()

                if is_my_turn and room["turn_stage"] == "HOLDING_DRAWN" and room["drawn_card"]:
                    dc = room["drawn_card"]
                    st.markdown("You are holding:")
                    st.markdown(render_card_html(dc, face_up=True, slot_label="Drawn Card"), unsafe_allow_html=True)
                    st.caption("Swap it with one of your cards below, OR discard it directly:")

                    if room["drawn_from"] == "DECK":
                        pwr = card_power(dc)
                        btn_lbl = f"🗑️ Discard & Use Power ({power_label(pwr)})" if pwr else "🗑️ Discard Card"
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
                    st.info(f"**Action Card Power Active:** {power_label(pwr)}")

                    if pwr == "PEEK_OWN":
                        if room["temp_peek"] is None:
                            p_slot = st.selectbox(
                                "Choose your card slot to peek:",
                                options=list(range(len(me["hand"]))),
                                format_func=lambda x: f"My Card #{x + 1}",
                            )
                            if st.button("👁️ Reveal Card", type="primary", use_container_width=True):
                                room["temp_peek"] = {"target": "OWN", "slot": p_slot}
                                log_event(room, f"👁️ **{me['name']}** peeked at their own Card #{p_slot + 1}.")
                                st.rerun()
                        else:
                            s_idx = room["temp_peek"]["slot"]
                            st.markdown(
                                render_card_html(me["hand"][s_idx], face_up=True, slot_label=f"Your Card #{s_idx + 1}"),
                                unsafe_allow_html=True,
                            )
                            if st.button("✅ Done Peeking", type="primary", use_container_width=True):
                                finish_turn(room)
                                st.rerun()

                    elif pwr in ["SPY_OPP", "KING_LOOK_SWAP"]:
                        if room["temp_peek"] is None:
                            opp_map = {o["id"]: o for o in opponents}
                            target_id = st.selectbox(
                                "Choose opponent to spy on:",
                                options=list(opp_map.keys()),
                                format_func=lambda oid: opp_map[oid]["name"],
                            )
                            target_opp = opp_map[target_id]
                            o_slot = st.selectbox(
                                "Choose opponent's card slot:",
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
                                    slot_label=f"{target_opp['name']}'s Card #{o_slot + 1}",
                                ),
                                unsafe_allow_html=True,
                            )
                            if pwr == "KING_LOOK_SWAP":
                                my_s = st.selectbox(
                                    "Optional: Swap with which of your cards?",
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
                                        f"👑 **{me['name']}** swapped their Card #{my_s + 1} with **{target_opp['name']}**'s Card #{o_slot + 1}!",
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
                        if c_b1.button("🔄 Execute Blind Swap", type="primary", use_container_width=True):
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

                # Recent Activity Log
                st.divider()
                for entry in reversed(room["logs"][-5:]):
                    st.markdown(f"<div style='font-size:0.8rem;margin-bottom:3px;'>{entry}</div>", unsafe_allow_html=True)

        # ---------------- PLAYER'S OWN HAND ---------------- #
        st.divider()
        st.subheader(f"🖐️ Your Hand ({me['name']}) — {len(me['hand'])} Cards")
        hand_cols = st.columns(max(1, len(me["hand"])))
        for idx, card in enumerate(me["hand"]):
            with hand_cols[idx]:
                st.markdown(
                    render_card_html(card, face_up=False, slot_label=f"Slot #{idx + 1}"),
                    unsafe_allow_html=True,
                )

                if is_my_turn and room["turn_stage"] == "HOLDING_DRAWN" and room["drawn_card"]:
                    if st.button(f"🔄 Swap #{idx + 1}", key=f"swap_slot_{idx}", type="primary", use_container_width=True):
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
                    if st.button(f"⚡ Match Discard #{idx + 1}", key=f"match_slot_{idx}", use_container_width=True):
                        chosen = me["hand"][idx]
                        if chosen["rank"] == top_discard["rank"]:
                            popped = me["hand"].pop(idx)
                            room["discard"].append(popped)
                            log_event(
                                room,
                                f"⚡ **SNAP MATCH!** **{me['name']}** matched **{popped['rank']}{popped['suit']}** and shed a card!",
                            )
                        else:
                            penalty = draw_from_deck(room)
                            me["hand"].append(penalty)
                            log_event(
                                room,
                                f"❌ **Wrong Match!** **{me['name']}** guessed Slot #{idx + 1} (was {chosen['rank']}{chosen['suit']}) and drew a penalty card!",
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