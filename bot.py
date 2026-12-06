import os
import sys
import asyncio
from pyrogram import Client, filters
from pyrogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from pytgcalls import PyTgCalls
from pytgcalls.types import MediaStream, AudioQuality

import config
from filters_engine import build_ffmpeg_filters

# ================= CLIENT INITIALIZATION =================
bot = Client(
    "BlazeController",
    api_id=config.33408290,
    api_hash=config."11a1083b250018c7b1a11b466eac7d84",
    bot_token=config.9035717596:AAFjtF0DFcX0t4y9g6Nc1W7AxjPAA5gGqNQ,
)

RAW_SESSIONS = [
    config.SESSION_1,
    config.SESSION_2,
    config.SESSION_3,
    config.SESSION_4,
    config.SESSION_5,
]

assistants = []
calls = []

for idx, sess in enumerate(RAW_SESSIONS, start=1):
    if sess and sess.strip() and not sess.startswith("your_"):
        client = Client(
            f"BlazeAssistant_{idx}",
            api_id=config.33408290,
            api_hash=config."11a1083b250018c7b1a11b466eac7d84",
            session_string=sess.strip(BQIndG0AQoCa9rgaGeA2qFcSH5oJs0KZSv99fyBLCoKbc0LDFr9GSyQlKUd0DhvJC5C_1m9g4N9SltkEtb7cyOasKiZBT5GM8z4ozH-PcOFAW2vvH6-L3QdFwrYNPCXwy13TgZvWUNjYUdxzO03vtiyFEet8eguj-6HzP7htbWu66cPDtoYgypqL0bp1DRSTU8BIuDb1vsmLkiqy_d1DoV702v1mznqpA9cSDnemWw8aMWFLSezmcQhl5WqXiA91pyZsKpe_VVmQ6HXtXuGhLcbIM2zGV9yK-1aPSzArLA5HEbtbeJ5YU5ZAyWy3V1f6U2mMQsZAWyudFSi5j9cH7_gmyA3BgAAAAAHxQ8A7AA),
        )
        assistants.append(client)
        calls.append(PyTgCalls(client))

# ================= GLOBAL RELAY STATE =================
SUDO_USERS = {7302758798}

STATE = {
    "source_chat": None,
    "target_chat": None,
    "pro_count": 1,          # 1 to 5 synchronized fighter IDs
    "volume": 100,           # 1 - 10000
    "bass": 0,               # 0 - 2400
    "gain": 0,               # 0 - 2400
    "treble": 0,             # 0 - 2400
    "sharpness": 0,          # 0 - 2400
    "echo": "off",           # off | cave | dj
    "automute": False,
    "merge": False,
    "pc_mode": "off",        # off | wave | camera
    "pc_color": "#000000",
    "pc_media": None,
    "pipe_file": "live_relay.raw",
}

PRESETS = {
    "default": {"volume": 100, "bass": 0, "gain": 0, "treble": 0, "sharpness": 0, "echo": "off"},
    "basshead": {"volume": 600, "bass": 2000, "gain": 900, "treble": 400, "sharpness": 800, "echo": "off"},
    "clarity": {"volume": 350, "bass": 300, "gain": 600, "treble": 1400, "sharpness": 2100, "echo": "off"},
    "stadium": {"volume": 800, "bass": 1200, "gain": 1000, "treble": 1100, "sharpness": 1300, "echo": "dj"},
    "overdrive": {"volume": 4500, "bass": 2200, "gain": 2000, "treble": 1800, "sharpness": 2200, "echo": "off"},
}


def is_authorized(user_id: int) -> bool:
    return user_id in SUDO_USERS


def active_calls():
    count = min(STATE["pro_count"], len(calls))
    return calls[:max(1, count)]


async def refresh_stream():
    """Applies current EQ & Video settings live to all active fighter IDs."""
    if not STATE["target_chat"] or not calls:
        return

    af_filters = build_ffmpeg_filters(STATE)
    ffmpeg_params = f'-af "{af_filters}"'

    # If /pc voice-reactive waveform mode is active
    if STATE["pc_mode"] == "wave":
        color = STATE["pc_color"].lstrip("#")
        vf = (
            f"color=c=0x{color}:s=1280x720[bg];"
            f"[0:a]showwaves=s=1280x360:mode=cline:colors=0x00ffff[fg];"
            f"[bg][fg]overlay=(W-w)/2:(H-h)/2"
        )
        stream = MediaStream(
            STATE["pipe_file"],
            audio_parameters=AudioQuality.STUDIO,
            ffmpeg_parameters=f'-filter_complex "{vf};{af_filters}"',
        )
    else:
        stream = MediaStream(
            STATE["pipe_file"],
            audio_parameters=AudioQuality.STUDIO,
            ffmpeg_parameters=ffmpeg_params,
        )

    for call in active_calls():
        try:
            await call.play(STATE["target_chat"], stream)
            if STATE["automute"]:
                await call.mute_stream(STATE["target_chat"])
        except Exception as e:
            print(f"[Stream Error] {e}")


# ================= VOICE CHAT COMMANDS =================
@bot.on_message(filters.command(["start", "help"]))
async def cmd_help(_, m: Message):
    guide = (
        "**Blaze VC Relay — Command Guide**\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        "**Voice chat**\n"
        "• `/record` [chat_id] — connect the source voice chat\n"
        "• `/join <chat_id>` — connect the target and start relaying\n"
        "• `/pro <1-5>` — select 1–5 synchronized fighter IDs\n"
        "• `/leaveplay` / `/leavevc` — leave the target voice chat\n"
        "• `/leaverecord` — leave the source voice chat\n"
        "• `/leave` / `/leaveall` / `/stop` — leave both voice chats\n"
        "• `/status` — view the active relay status\n"
        "• `/pc [wave|off]` — live voice-reactive PC screen share\n"
        "• `/setcolor <hex>` / `/setimg` / `/setvid` — customize `/pc` background\n\n"
        "**Audio controls**\n"
        "• `/volume <1-10000>` — output volume\n"
        "• `/bass <0-2400>` — low-end boost\n"
        "• `/gain <0-2400>` — digital gain\n"
        "• `/treble <0-2400>` — high-frequency detail\n"
        "• `/sharpness <0-2400>` — speech presence\n"
        "• `/shabbir` — apply the recommended voice profile\n"
        "• `/voiceprofile clean|balanced|maximum` — professional voice profiles\n"
        "• `/preset [name]` — list or apply an EQ preset\n"
        "• `/echo [cave|dj|off]` — reverb or DJ delay\n"
        "• `/audio` — open live audio controls\n"
        "• `/mute` / `/unmute` — control output\n"
        "• `/automute on|off` — auto-mute on join\n"
        "• `/merge [on|off|status]` — live opponent scan + auto counter-EQ\n"
        "• `/blast` — maximum output; use carefully\n\n"
        "**Account & admin**\n"
        "• `/mystatus` / `/plans` — account status\n"
        "• `/joingc <link>` — join a group or channel\n"
        "• `/setname <name>` — update the assistant name\n"
        "• `/sudo <id>` / `/owner` — manage access\n"
        "• `/restart` — restart the service"
    )
    await m.reply(guide)


@bot.on_message(filters.command("record"))
async def cmd_record(_, m: Message):
    if not is_authorized(m.from_user.id):
        return
    if not calls:
        return await m.reply("❌ Koi bhi valid `SESSION_1` configured nahi hai.")

    chat_id = int(m.command[1]) if len(m.command) > 1 else m.chat.id
    STATE["source_chat"] = chat_id

    if os.path.exists(STATE["pipe_file"]):
        os.remove(STATE["pipe_file"])
    os.mkfifo(STATE["pipe_file"])

    await calls[0].record(chat_id, STATE["pipe_file"])
    await m.reply(f"🎙 **Source Connected:** `{chat_id}` se audio capture start ho gaya hai.")


@bot.on_message(filters.command("join"))
async def cmd_join(_, m: Message):
    if not is_authorized(m.from_user.id):
        return
    if len(m.command) < 2:
        return await m.reply("❌ Usage: `/join <target_chat_id>`")

    target_id = int(m.command[1])
    STATE["target_chat"] = target_id
    await refresh_stream()
    await m.reply(
        f"🔊 **Relay Active:** `{STATE['source_chat']}` ➡️ `{target_id}`\n"
        f"⚔️ **Active Fighter IDs:** `{len(active_calls())}`"
    )


@bot.on_message(filters.command("pro"))
async def cmd_pro(_, m: Message):
    if not is_authorized(m.from_user.id):
        return
    if len(m.command) < 2 or not m.command[1].isdigit():
        return await m.reply(f"⚔️ Current Fighter IDs: `{STATE['pro_count']}` (Available: `{len(calls)}`)\nUsage: `/pro <1-5>`")

    count = max(1, min(5, int(m.command[1])))
    STATE["pro_count"] = min(count, len(calls))
    await refresh_stream()
    await m.reply(f"🔥 **Pro Mode:** `{STATE['pro_count']}` synchronized fighter ID(s) active!")


@bot.on_message(filters.command(["leaveplay", "leavevc"]))
async def cmd_leave_target(_, m: Message):
    if not is_authorized(m.from_user.id) or not STATE["target_chat"]:
        return
    for call in calls:
        try:
            await call.leave_call(STATE["target_chat"])
        except Exception:
            pass
    STATE["target_chat"] = None
    await m.reply("🛑 Target VC se disconnect ho gaya.")


@bot.on_message(filters.command("leaverecord"))
async def cmd_leave_record(_, m: Message):
    if not is_authorized(m.from_user.id) or not STATE["source_chat"]:
        return
    try:
        await calls[0].leave_call(STATE["source_chat"])
    except Exception:
        pass
    STATE["source_chat"] = None
    await m.reply("🛑 Source VC recording stopped.")


@bot.on_message(filters.command(["leave", "leaveall", "stop"]))
async def cmd_leave_all(_, m: Message):
    if not is_authorized(m.from_user.id):
        return
    for cid in [STATE["source_chat"], STATE["target_chat"]]:
        if cid:
            for call in calls:
                try:
                    await call.leave_call(cid)
                except Exception:
                    pass
    STATE["source_chat"] = None
    STATE["target_chat"] = None
    await m.reply("⏹ **Stopped:** Dono voice chats se leave kar diya gaya.")


@bot.on_message(filters.command("pc"))
async def cmd_pc(_, m: Message):
    if not is_authorized(m.from_user.id):
        return
    mode = m.command[1].lower() if len(m.command) > 1 else "wave"
    if mode not in ["wave", "off", "camera"]:
        return await m.reply("Usage: `/pc [wave|off]`")
    STATE["pc_mode"] = "wave" if mode in ["wave", "camera"] else "off"
    await refresh_stream()
    await m.reply(f"🖥 **PC Reactive Visualizer:** `{STATE['pc_mode'].upper()}`")


@bot.on_message(filters.command("setcolor"))
async def cmd_setcolor(_, m: Message):
    if not is_authorized(m.from_user.id) or len(m.command) < 2:
        return
    STATE["pc_color"] = m.command[1]
    await refresh_stream()
    await m.reply(f"🎨 `/pc` background color set to `{STATE['pc_color']}`")


@bot.on_message(filters.command(["setimg", "setvid"]))
async def cmd_setmedia(_, m: Message):
    if not is_authorized(m.from_user.id):
        return
    if not m.reply_to_message:
        return await m.reply("Kisi photo ya video ko reply karke command use karein.")
    path = await m.reply_to_message.download()
    STATE["pc_media"] = path
    await m.reply(f"🖼 Custom `/pc` media saved: `{os.path.basename(path)}`")


# ================= AUDIO CONTROLS =================
@bot.on_message(filters.command(["volume", "bass", "gain", "treble", "sharpness"]))
async def cmd_eq(_, m: Message):
    if not is_authorized(m.from_user.id):
        return
    cmd = m.command[0].lower()
    if len(m.command) < 2 or not m.command[1].isdigit():
        return await m.reply(f"🎚 Current **{cmd}**: `{STATE[cmd]}`")

    val = int(m.command[1])
    max_val = 10000 if cmd == "volume" else 2400
    STATE[cmd] = max(0, min(val, max_val))
    await refresh_stream()
    await m.reply(f"🎚 **{cmd.capitalize()}** set to `{STATE[cmd]}`")


@bot.on_message(filters.command(["voiceprofile", "profilevoice", "shabbir"]))
async def cmd_voiceprofile(_, m: Message):
    if not is_authorized(m.from_user.id):
        return
    cmd = m.command[0].lower()
    mode = "shabbir" if cmd == "shabbir" else (m.command[1].lower() if len(m.command) > 1 else "clean")

    if mode == "clean":
        STATE.update({"volume": 120, "bass": 200, "gain": 150, "treble": 300, "sharpness": 500})
    elif mode == "balanced":
        STATE.update({"volume": 350, "bass": 850, "gain": 650, "treble": 750, "sharpness": 950})
    elif mode == "maximum":
        STATE.update({"volume": 2800, "bass": 2100, "gain": 1900, "treble": 1700, "sharpness": 2100})
    elif mode == "shabbir":
        STATE.update({"volume": 1800, "bass": 1700, "gain": 1450, "treble": 1250, "sharpness": 1950})
    else:
        return await m.reply("Available profiles: `clean`, `balanced`, `maximum`, `shabbir`")

    await refresh_stream()
    await m.reply(f"⚡ Voice Profile **{mode.upper()}** applied!")


@bot.on_message(filters.command("preset"))
async def cmd_preset(_, m: Message):
    if not is_authorized(m.from_user.id):
        return
    if len(m.command) < 2:
        names = ", ".join(f"`{k}`" for k in PRESETS.keys())
        return await m.reply(f"🎛 **Available EQ Presets:** {names}\nUsage: `/preset <name>`")

    name = m.command[1].lower()
    if name not in PRESETS:
        return await m.reply("❌ Invalid preset name.")
    STATE.update(PRESETS[name])
    await refresh_stream()
    await m.reply(f"🎛 EQ Preset **{name.upper()}** applied!")


@bot.on_message(filters.command("echo"))
async def cmd_echo(_, m: Message):
    if not is_authorized(m.from_user.id):
        return
    mode = m.command[1].lower() if len(m.command) > 1 else "off"
    if mode not in ["cave", "dj", "off"]:
        return await m.reply("Usage: `/echo [cave|dj|off]`")
    STATE["echo"] = mode
    await refresh_stream()
    await m.reply(f"🌌 Echo mode set to **{mode.upper()}**")


@bot.on_message(filters.command("blast"))
async def cmd_blast(_, m: Message):
    if not is_authorized(m.from_user.id):
        return
    STATE.update({"volume": 10000, "bass": 2400, "gain": 2400, "treble": 2400, "sharpness": 2400})
    await refresh_stream()
    await m.reply("💥 **BLAST MODE ACTIVATED!** Maximum output active.")


@bot.on_message(filters.command(["mute", "unmute"]))
async def cmd_mute(_, m: Message):
    if not is_authorized(m.from_user.id) or not STATE["target_chat"]:
        return
    mute = m.command[0].lower() == "mute"
    for call in active_calls():
        if mute:
            await call.mute_stream(STATE["target_chat"])
        else:
            await call.unmute_stream(STATE["target_chat"])
    await m.reply("🔇 Output muted." if mute else "🔊 Output unmuted.")


@bot.on_message(filters.command("automute"))
async def cmd_automute(_, m: Message):
    if not is_authorized(m.from_user.id) or len(m.command) < 2:
        return
    STATE["automute"] = m.command[1].lower() == "on"
    await m.reply(f"🔕 Auto-mute on join: **{'ON' if STATE['automute'] else 'OFF'}**")


@bot.on_message(filters.command("merge"))
async def cmd_merge(_, m: Message):
    if not is_authorized(m.from_user.id):
        return
    arg = m.command[1].lower() if len(m.command) > 1 else "status"
    if arg == "on":
        STATE["merge"] = True
        STATE.update({"sharpness": 2200, "gain": 1600, "bass": 1500})
        await refresh_stream()
    elif arg == "off":
        STATE["merge"] = False
    await m.reply(f"🧬 **Merge Counter-EQ:** `{'ON' if STATE['merge'] else 'OFF'}`")


@bot.on_message(filters.command("audio"))
async def cmd_audio_panel(_, m: Message):
    if not is_authorized(m.from_user.id):
        return
    kb = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🔊 Vol +200", callback_data="eq_vol_up"),
            InlineKeyboardButton("🔉 Vol -200", callback_data="eq_vol_dn"),
        ],
        [
            InlineKeyboardButton("🔥 Bass +300", callback_data="eq_bass_up"),
            InlineKeyboardButton("⚡ Gain +300", callback_data="eq_gain_up"),
        ],
        [
            InlineKeyboardButton("🎙 Shabbir Profile", callback_data="eq_shabbir"),
            InlineKeyboardButton("💥 BLAST", callback_data="eq_blast"),
        ],
        [
            InlineKeyboardButton("🔄 Reset Default", callback_data="eq_reset"),
        ],
    ])
    await m.reply("🎛 **Live Audio Control Panel**", reply_markup=kb)


@bot.on_callback_query(filters.regex("^eq_"))
async def cb_audio_panel(_, q: CallbackQuery):
    if not is_authorized(q.from_user.id):
        return await q.answer("Unauthorized!", show_alert=True)

    action = q.data
    if action == "eq_vol_up":
        STATE["volume"] = min(10000, STATE["volume"] + 200)
    elif action == "eq_vol_dn":
        STATE["volume"] = max(1, STATE["volume"] - 200)
    elif action == "eq_bass_up":
        STATE["bass"] = min(2400, STATE["bass"] + 300)
    elif action == "eq_gain_up":
        STATE["gain"] = min(2400, STATE["gain"] + 300)
    elif action == "eq_shabbir":
        STATE.update({"volume": 1800, "bass": 1700, "gain": 1450, "treble": 1250, "sharpness": 1950})
    elif action == "eq_blast":
        STATE.update({"volume": 10000, "bass": 2400, "gain": 2400, "treble": 2400, "sharpness": 2400})
    elif action == "eq_reset":
        STATE.update(PRESETS["default"])

    await refresh_stream()
    await q.answer(
        f"Vol: {STATE['volume']} | Bass: {STATE['bass']} | Gain: {STATE['gain']}",
        show_alert=False,
    )


@bot.on_message(filters.command("status"))
async def cmd_status(_, m: Message):
    if not is_authorized(m.from_user.id):
        return
    text = (
        f"📊 **Blaze VC Relay Status**\n"
        f"• **Source VC:** `{STATE['source_chat']}`\n"
        f"• **Target VC:** `{STATE['target_chat']}`\n"
        f"• **Fighter IDs (`/pro`):** `{STATE['pro_count']}/{len(calls)}`\n"
        f"• **Volume:** `{STATE['volume']}` | **Gain:** `{STATE['gain']}`\n"
        f"• **Bass:** `{STATE['bass']}` | **Treble:** `{STATE['treble']}` | **Sharpness:** `{STATE['sharpness']}`\n"
        f"• **Echo:** `{STATE['echo']}` | **PC Mode:** `{STATE['pc_mode']}`"
    )
    await m.reply(text)


# ================= ACCOUNT & ADMIN =================
@bot.on_message(filters.command(["plans", "mystatus"]))
async def cmd_mystatus(_, m: Message):
    role = "Owner" if m.from_user.id == config.OWNER_ID else ("Sudo" if is_authorized(m.from_user.id) else "Free")
    await m.reply(f"🪪 **Account Status**\n• **User ID:** `{m.from_user.id}`\n• **Access Level:** `{role}`\n• **Loaded Sessions:** `{len(calls)}`")


@bot.on_message(filters.command("subscribe"))
async def cmd_subscribe(_, m: Message):
    ref = m.command[1] if len(m.command) > 1 else "N/A"
    await bot.send_message(config.OWNER_ID, f"💳 **Subscription Request** from `{m.from_user.id}`\nRef: `{ref}`")
    await m.reply("✅ Payment reference owner ko bhej diya gaya hai.")


@bot.on_message(filters.command("joingc"))
async def cmd_joingc(_, m: Message):
    if not is_authorized(m.from_user.id) or len(m.command) < 2:
        return
    link = m.command[1]
    joined = []
    for idx, app in enumerate(assistants, start=1):
        try:
            chat = await app.join_chat(link)
            joined.append(f"ID-{idx}: {chat.title}")
        except Exception as e:
            joined.append(f"ID-{idx}: Failed ({e})")
    await m.reply("✅ **Join Report:**\n" + "\n".join(joined))


@bot.on_message(filters.command("setname"))
async def cmd_setname(_, m: Message):
    if not is_authorized(m.from_user.id) or len(m.command) < 2:
        return
    new_name = " ".join(m.command[1:])
    for app in assistants:
        try:
            await app.update_profile(first_name=new_name)
        except Exception:
            pass
    await m.reply(f"👤 All assistant names updated to **{new_name}**")


@bot.on_message(filters.command(["sudo", "owner"]))
async def cmd_sudo(_, m: Message):
    if m.from_user.id != config.OWNER_ID:
        return
    if len(m.command) < 2:
        return await m.reply(f"🛡 **Owner:** `{config.OWNER_ID}`\n**Sudo Users:** `{list(SUDO_USERS)}`")
    uid = int(m.command[1])
    if uid in SUDO_USERS and uid != config.OWNER_ID:
        SUDO_USERS.remove(uid)
        await m.reply(f"❌ Removed `{uid}` from Sudo.")
    else:
        SUDO_USERS.add(uid)
        await m.reply(f"✅ Added `{uid}` to Sudo.")


@bot.on_message(filters.command("restart"))
async def cmd_restart(_, m: Message):
    if m.from_user.id != config.OWNER_ID:
        return
    await m.reply("🔄 Restarting Blaze VC Relay...")
    os.execv(sys.executable, [sys.executable] + sys.argv)


# ================= STARTUP =================
async def main():
    await bot.start()
    for app in assistants:
        await app.start()
    for call in calls:
        await call.start()
    print(f"Blaze VC Relay Online! Loaded {len(calls)} assistant session(s).")
    await asyncio.Event().wait()


if __name__ == "__main__":
    asyncio.run(main())
