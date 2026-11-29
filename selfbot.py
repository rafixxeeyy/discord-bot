
import asyncio, json, os, discord

def load_config():
    accounts = []
    i = 0
    while True:
        token = os.environ.get(f"TOKEN_{i}")
        if not token:
            break
        accounts.append({
            "token": token,
            "watch_users": os.environ.get(f"WATCH_{i}", "").split(","),
            "react_emoji": os.environ.get(f"EMOJI_{i}", "🔥"),
            "vc_channel_id": int(v) if (v := os.environ.get(f"VC_{i}")) else None
        })
        i += 1
    return accounts

def make_selfbot(account):
    client = discord.Client()
    watch = set(str(x) for x in account["watch_users"])
    emoji = account["react_emoji"]
    vc_id = account["vc_channel_id"]

    @client.event
    async def on_ready():
        print(f"[+] {client.user} ready")
        if vc_id:
            asyncio.create_task(join_vc(client, vc_id))

    @client.event
    async def on_message(msg):
        if str(msg.author.id) in watch and msg.author.id != client.user.id:
            try:
                await msg.add_reaction(emoji)
                print(f"[react] {emoji} → {msg.author}")
            except discord.HTTPException as e:
                print(f"[err] {e}")
    return client

async def join_vc(client, channel_id):
    await client.wait_until_ready()
    while True:
        ch = client.get_channel(channel_id)
        if ch and isinstance(ch, discord.VoiceChannel):
            try:
                vc = await ch.connect(self_deaf=True, self_mute=True)
                print(f"[vc] joined {ch.name}")
                while vc.is_connected():
                    await asyncio.sleep(15)
                await vc.disconnect(force=True)
            except Exception as e:
                print(f"[vc err] {e}")
        await asyncio.sleep(5)

async def run_account(account):
    client = make_selfbot(account)
    try:
        await client.start(account["token"])
    except discord.LoginFailure:
        print("[!] Token invalid")
    except Exception as e:
        print(f"[!] {e}")

async def main():
    accounts = load_config()
    print(f"[*] {len(accounts)} accounts...")
    await asyncio.gather(*[asyncio.create_task(run_account(a)) for a in accounts])

asyncio.run(main())
