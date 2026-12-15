# server/main.py
import asyncio
import json
import random
import uuid
import time
from typing import List, Optional, Dict
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

# -------------------- App Setup --------------------
app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -------------------- Constants --------------------
COLORS = ["red", "yellow", "green", "blue"]
RANKS = ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "skip", "reverse", "+2"]

TIMEOUT_SECONDS = 120  # ถ้าไม่ส่ง message หรือ ping เกินค่านี้ -> ถูกถอดออก

# -------------------- Deck & Player --------------------
def build_deck():
    deck = []
    # one 0 per color
    for c in COLORS:
        deck.append({"color": c, "rank": "0"})
    # two of each 1-9 and action cards per color
    for r in RANKS[1:]:
        for c in COLORS:
            deck.extend([{"color": c, "rank": r}, {"color": c, "rank": r}])
    # wilds
    for _ in range(4):
        deck.append({"color": "wild", "rank": "wild"})
        deck.append({"color": "wild", "rank": "+4"})
    random.shuffle(deck)
    return deck


class Player:
    def __init__(self, pid: str, name: str, ws: Optional[WebSocket]):
        self.id = pid
        self.name = name
        self.ws = ws
        self.hand: List[dict] = []
        self.said_uno = False
        self.last_seen = time.time()  # for timeout/reconnect


# -------------------- Room --------------------
class Room:
    def __init__(self, room_id: str):
        self.id = room_id
        self.players: List[Player] = []
        self.deck: List[dict] = build_deck()
        self.discard: List[dict] = []
        self.turn_idx: int = 0
        self.direction: int = 1
        self.started: bool = False
        self.pending_draw: int = 0
        self.pending_type: Optional[str] = None  # "+2" or "+4"
        self.lock = asyncio.Lock()

    def serialize_public(self):
        top = self.discard[-1] if self.discard else None
        return {
            "roomId": self.id,
            "players": [{"id": p.id, "name": p.name, "count": len(p.hand)} for p in self.players],
            "top": top,
            "turn": self.players[self.turn_idx].id if self.players else None,
            "direction": self.direction,
            "started": self.started,
            "pendingDraw": self.pending_draw,
            "pendingType": self.pending_type,
        }

    def next_index(self, steps=1):
        n = len(self.players)
        if n == 0:
            return 0
        return (self.turn_idx + self.direction * steps) % n

    def next_turn(self, steps=1):
        self.turn_idx = self.next_index(steps)

    def ensure_draw_pile(self):
        if not self.deck and len(self.discard) > 1:
            top = self.discard[-1]
            pile = self.discard[:-1]
            random.shuffle(pile)
            self.deck = pile
            self.discard = [top]

    def draw_cards(self, count: int) -> List[dict]:
        drawn = []
        for _ in range(count):
            self.ensure_draw_pile()
            if not self.deck:
                break
            drawn.append(self.deck.pop())
        return drawn


rooms: Dict[str, Room] = {}

# -------------------- Helper Functions --------------------
async def send_state(room: Room):
    """ส่งสถานะเกม (เมื่อเกมเริ่มแล้ว)"""
    state = room.serialize_public()
    for p in room.players:
        try:
            # ส่งข้อมูลสถานะ + ข้อมูลผู้รับ (hand)
            await p.ws.send_text(json.dumps({
                "type": "state",
                "state": state,
                "you": {"id": p.id, "name": p.name, "hand": p.hand}
            }))
        except:
            # ถ้าส่งไม่สำเร็จ ไม่ต้อง crash
            pass


async def send_lobby_state(room: Room):
    """ส่งสถานะ Lobby (ก่อนเริ่มเกม)"""
    data = {
        "type": "lobby_state",
        "players": [{"id": p.id, "name": p.name} for p in room.players],
        "canStart2": len(room.players) >= 2,
        "canStart4": len(room.players) == 4
    }
    for p in room.players:
        try:
            await p.ws.send_text(json.dumps(data))
        except:
            pass


def is_playable(card: dict, top: Optional[dict]) -> bool:
    if top is None:
        return True
    top_color = top.get("setColor") or top.get("color")
    if card["color"] == "wild":
        return True
    if card["color"] == top_color:
        return True
    if card["rank"] == top.get("rank"):
        return True
    return False


async def check_winner_and_end(room: Room, player: Player):
    if len(player.hand) == 0:
        # ประกาศผู้ชนะให้ทุกคน
        for p in room.players:
            try:
                await p.ws.send_text(json.dumps({
                    "type": "game_over",
                    "winner": {"id": player.id, "name": player.name}
                }))
            except:
                pass
        room.started = False
        # หลังจบเกม ส่ง lobby state ให้ผู้เล่นที่เหลือ (ให้ UI กลับไปหน้า lobby)
        await send_lobby_state(room)
        return True
    return False


async def remove_player(room: Room, pid: str):
    """ลบผู้เล่นจากห้องอย่างปลอดภัย และส่งสถานะอัปเดต (lobby หรือ state)"""
    idx = next((i for i, p in enumerate(room.players) if p.id == pid), None)
    if idx is None:
        return
    was_turn = (len(room.players) > 0 and room.players[room.turn_idx].id == pid)
    room.players.pop(idx)
    if not room.players:
        # ถ้าไม่มีผู้เล่นแล้ว ให้ลบห้องจาก dict
        rooms.pop(room.id, None)
        return
    # ปรับ turn_idx ให้อยู่ในช่วง (0..n-1)
    room.turn_idx = room.turn_idx % len(room.players)
    # ถ้าคนที่โดนลบเป็นคนที่กำลังเล่น ให้ย้ายตาไปคนถัดไป
    if was_turn:
        pass
    # ถ้าเกมยังไม่เริ่ม ส่ง lobby state, ถ้าเริ่มแล้ว ส่ง state
    if room.started:
        await send_state(room)
    else:
        await send_lobby_state(room)


# -------------------- Background monitor (timeout) --------------------
async def monitor_rooms():
    while True:
        await asyncio.sleep(8)
        now = time.time()
        for room_id in list(rooms.keys()):
            room = rooms.get(room_id)
            if room is None:
                continue
            async with room.lock:
                to_remove = []
                for p in list(room.players):
                    if now - p.last_seen > TIMEOUT_SECONDS:
                        to_remove.append(p.id)
                for pid in to_remove:
                    await remove_player(room, pid)
                # ถ้าห้องว่าง ให้ลบทิ้ง
                if not room.players:
                    rooms.pop(room_id, None)


@app.on_event("startup")
async def startup_event():
    # เริ่ม background task ตรวจ timeout
    asyncio.create_task(monitor_rooms())

# -------------------- Game lifecycle --------------------
async def start_game(room: Room):
    """เริ่มเกมจริง: แจกไพ่ ตั้งค่า deck/discard และส่ง state ให้ผู้เล่น"""
    if room.started or len(room.players) < 2:
        return
    room.started = True
    room.deck = build_deck()
    room.discard = []
    room.turn_idx = 0
    room.direction = 1
    room.pending_draw = 0
    room.pending_type = None

    # แจกไพ่ 7 ใบต่อคน
    for _ in range(7):
        for pl in room.players:
            pl.hand.extend(room.draw_cards(1))
            pl.said_uno = False

    # วางไพ่บน discard (ใบบนสุด)
    c = room.draw_cards(1)
    if c:
        top = c[0]
        room.discard.append(top)

    # ส่ง state เกมให้ทุกคน
    await send_state(room)

# -------------------- WebSocket --------------------
@app.websocket("/ws/{room_id}")
async def ws_room(ws: WebSocket, room_id: str):
    await ws.accept()
    player: Optional[Player] = None
    try:
        join_raw = await ws.receive_text()
        try:
            jo = json.loads(join_raw)
            name = (jo.get("name") or "Guest")[:20]
            reconnect_pid = jo.get("pid")
        except Exception:
            await ws.close()
            return

        room = rooms.setdefault(room_id, Room(room_id))
        async with room.lock:
            if reconnect_pid:
                existing = next((p for p in room.players if p.id == reconnect_pid), None)
                if existing:
                    existing.ws = ws
                    existing.last_seen = time.time()
                    existing.name = name
                    player = existing
                else:
                    pid = str(uuid.uuid4())
                    player = Player(pid, name, ws)
                    room.players.append(player)
            else:
                pid = str(uuid.uuid4())
                player = Player(pid, name, ws)
                room.players.append(player)

            try:
                await ws.send_text(json.dumps({"type": "joined", "pid": player.id}))
            except:
                pass

            if room.started:
                await send_state(room)
            else:
                await send_lobby_state(room)

        while True:
            try:
                raw = await ws.receive_text()
            except WebSocketDisconnect:
                break
            player.last_seen = time.time()
            msg = {}
            try:
                msg = json.loads(raw)
            except:
                continue
            async with room.lock:
                await handle_message(room, player, msg)

    finally:
        if player:
            async with room.lock:
                await remove_player(room, player.id)
        try:
            await ws.close()
        except:
            pass

# -------------------- Message Handling --------------------
async def handle_message(room: Room, player: Player, msg: dict):
    t = msg.get("type")

    # 💬 CHAT system (เพิ่มใหม่)
    if t == "chat":
        text = (msg.get("text") or "").strip()
        if not text:
            return
        payload = {
            "type": "chat",
            "from": player.name,
            "pid": player.id,
            "text": text,
            "ts": int(time.time() * 1000),
        }
        for p in room.players:
            try:
                await p.ws.send_text(json.dumps(payload))
            except:
                pass
        return

    # heart / keepalive
    if t == "ping":
        player.last_seen = time.time()
        return

    # Lobby: rename
    if t == "rename":
        new_name = (msg.get("name") or "Guest")[:20]
        player.name = new_name
        if not room.started:
            await send_lobby_state(room)
        else:
            await send_state(room)
        return

    # Lobby: start game (manual)
    if t == "start_game":
        if not room.started and len(room.players) >= 2:
            await start_game(room)
        return

    # DRAW
    if t == "draw":
        if not room.players or room.players[room.turn_idx].id != player.id:
            return
        if room.pending_draw > 0:
            draw_n = room.pending_draw
            drawn = room.draw_cards(draw_n)
            player.hand.extend(drawn)
            room.pending_draw = 0
            room.pending_type = None
            room.next_turn(1)
            await send_state(room)
            return
        else:
            drawn = room.draw_cards(1)
            player.hand.extend(drawn)
            room.next_turn(1)
            await send_state(room)
            return

    # PLAY
    if t == "play":
        if not room.players or room.players[room.turn_idx].id != player.id:
            return
        try:
            idx = int(msg.get("index", -1))
        except:
            return
        if idx < 0 or idx >= len(player.hand):
            return
        card = player.hand[idx]
        top = room.discard[-1] if room.discard else None

        if room.pending_draw > 0:
            if card["rank"] != room.pending_type:
                return
            played = player.hand.pop(idx)
            if played["color"] == "wild":
                new_color = msg.get("color")
                if new_color in COLORS:
                    played["setColor"] = new_color
            room.discard.append(played)
            add = 4 if played["rank"] == "+4" else 2
            room.pending_draw += add
            room.pending_type = played["rank"]
            room.next_turn(1)
            await send_state(room)
            return

        if not is_playable(card, top):
            return

        played = player.hand.pop(idx)
        if played["color"] == "wild":
            new_color = msg.get("color")
            if new_color in COLORS:
                played["setColor"] = new_color
        room.discard.append(played)
        player.said_uno = bool(msg.get("uno", False)) and len(player.hand) == 1

        rank = played["rank"]
        advance = 1
        if rank == "reverse":
            room.direction *= -1
            if len(room.players) == 2:
                advance = 0
        elif rank == "skip":
            advance = 2
        elif rank == "+2":
            room.pending_draw += 2
            room.pending_type = "+2"
        elif rank == "+4":
            room.pending_draw += 4
            room.pending_type = "+4"

        ended = await check_winner_and_end(room, player)
        if ended:
            await send_state(room)
            return

        room.next_turn(advance)
        await send_state(room)
        return

    # CALL UNO
    if t == "call_uno":
        target_id = msg.get("target")
        target = next((p for p in room.players if p.id == target_id), None)
        if not target:
            return
        if len(target.hand) == 1 and not target.said_uno:
            target.hand.extend(room.draw_cards(2))
            await send_state(room)
        return

    # DECLARE UNO
    if t == "declare_uno":
        if len(player.hand) == 1:
            player.said_uno = True
            await send_state(room)
        return

    # REMATCH
    if t == "rematch":
        room.deck = build_deck()
        room.discard = []
        room.turn_idx = 0
        room.direction = 1
        room.started = False
        room.pending_draw = 0
        room.pending_type = None
        for p in room.players:
            p.hand = []
            p.said_uno = False
        await send_lobby_state(room)
        return

    return


# -------------------- HTTP Root --------------------
@app.get("/")
def root():
    return {"ok": True}

