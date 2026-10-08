import discord
from discord.ext import commands, tasks
import random
import asyncio
import datetime
from zoneinfo import ZoneInfo

# CONFIGURATION
TOKEN = 'MTU1Nzg1MzM1NTY0MzI0ODY3Mg.G5geNu.VkjHSkjnImESnKcFKc2cAas8cTgt87GzavAjBQ'
CHANNEL_ID = 1557855377536585728  
ROLE_ID = 1557843283445678111     

intents = discord.Intents.default()
intents.members = True 
intents.message_content = True  

bot = commands.Bot(command_prefix="!", intents=intents)

# Deep matrix pools mirroring the Wikipedia aircraft list categories
MANUFACTURERS = [
    "Boeing", "Airbus", "Lockheed Martin", "McDonnell Douglas", "Northrop Grumman", 
    "General Dynamics", "Cessna", "Piper", "Beechcraft", "Cirrus", "Antonov", 
    "Ilyushin", "Tupolev", "Sukhoi", "Mikoyan-Gurevich", "Dassault", "Eurofighter", 
    "Saab", "Embraer", "Bombardier", "De Havilland", "Vickers", "Avro", "Grumman", 
    "Fairchild Republic", "Rockwell", "Supermarine", "Messerschmitt", "Mitsubishi"
]

AIRFRAME_TYPES = [
    "Super", "Neo", "Max", "Dreamliner", "Stratofortress", "Raptor", "Lightning", 
    "Hornet", "Tomcat", "Fighting Falcon", "Thunderbolt", "Warthog", "Spirit", 
    "Blackbird", "Skyhawk", "Caravan", "Cherokee", "Bonanza", "Mriya", "Flanker"
]

DESCRIPTIONS = [
    "Long-range wide-body commercial airliner designed for transcontinental hub-to-hub operations.",
    "Supersonic twin-engine carrier-capable multirole fighter jet optimized for air superiority.",
    "Next-generation stealth heavy strategic bomber utilizing radar-evading flying-wing technology.",
    "High-efficiency narrow-body commercial transport aircraft used for short-to-medium haul routes.",
    "Single-engine high-wing utility aircraft widely deployed for flight training and general aviation.",
    "Strategic airlift heavy cargo transport aircraft engineered to carry outsized payload operations.",
    "All-weather tactical strike fighter aircraft featuring multi-mission avionics suites.",
    "Turbojet-powered experimental airframe built to test advanced supersonic flight envelopes.",
    "Twin-engine regional commuter jet optimized for high-frequency point-to-point networks.",
    "Classic historic warbird deployed extensively during global mid-century combat operations."
]

@bot.event
async def on_ready():
    print(f'Logged in successfully as {bot.user.name}')
    daily_plane_post.start() 

# Set the loop to run once every 24 hours
@tasks.loop(hours=24)
async def daily_plane_post():
    channel = bot.get_channel(CHANNEL_ID)
    if not channel:
        print(f"Cannot find channel ID: {CHANNEL_ID}")
        return

    # Algorithmically construct a random aircraft variant configuration from the matrix
    manufacturer = random.choice(MANUFACTURERS)
    
    # Generate unique series numbers (e.g., 737, A320, F-15)
    if manufacturer in ["Boeing", "McDonnell Douglas"]:
        series = str(random.choice([707, 727, 737, 747, 757, 767, 777, 787, 10, 11, 80]))
    elif manufacturer in ["Airbus"]:
        series = "A" + str(random.choice([220, 300, 310, 320, 330, 340, 350, 380]))
    elif manufacturer in ["Sukhoi", "Mikoyan-Gurevich", "Tupolev", "Ilyushin"]:
        series = str(random.choice([21, 27, 29, 31, 35, 57, 62, 76, 96, 144, 154]))
    else:
        series = str(random.choice([15, 16, 18, 22, 35, 51, 109, 172, 208, 350]))

    suffix = random.choice(["-800", "-1000", "ER", "LR", "neo", "MAX", "B", "C", " Mk.IV", ""])
    model = f"{series}{suffix}"
    type_name = random.choice(AIRFRAME_TYPES)
    description = random.choice(DESCRIPTIONS)
    icao_code = (manufacturer[:1] + series[:3]).upper()

    search_query = f"{manufacturer} {series} {type_name}".replace(" ", "+")
    image_search_url = f"https://google.com{search_query}&tbm=isch"
    
    try:
        embed = discord.Embed(
            title=f"✈️ Plane of the Day: {manufacturer} {model} '{type_name}'",
            description=f"[👉 Click here to view images of this aircraft variant]({image_search_url})",
            color=discord.Color.blue()
        )
        embed.add_field(name="Manufacturer", value=manufacturer, inline=True)
        embed.add_field(name="Model Designation", value=model, inline=True)
        embed.add_field(name="Estimated ICAO Prefix", value=icao_code, inline=True)
        embed.add_field(name="Operational Profile", value=description, inline=False)
        embed.set_footer(text="Infinite Global Airframe Engine • Scheduled Daily Post")
        
        await channel.send(content=f"<@&{ROLE_ID}> here is your Plane of the Day!", embed=embed)
        print(f"Successfully generated and posted: {manufacturer} {model}")
        
    except Exception as e:
        print(f"Error sending message to channel: {e}")

# This handles the exact delay to fire at 8:00 AM Eastern Time (Indianapolis)
@daily_plane_post.before_loop
async def before_daily_plane_post():
    await bot.wait_until_ready()
    
    # Target timezone for Indianapolis
    indy_tz = ZoneInfo("America/Indiana/Indianapolis")
    
    # Get current time in Indy
    now = datetime.datetime.now(indy_tz)
    
    # Target time is 8:00 AM today
    target_time = now.replace(hour=8, minute=0, second=0, microsecond=0)
    
    # If it is already past 8:00 AM today, shift target to 8:00 AM tomorrow
    if now >= target_time:
        target_time += datetime.timedelta(days=1)
        
    # Calculate how long to wait in seconds
    delay = (target_time - now).total_seconds()
    print(f"Scheduling system aligned. Waiting {delay/3600:.2f} hours until the next 8:00 AM Indy time post...")
    
    await asyncio.sleep(delay)

@bot.command()
async def testplane(ctx):
    await daily_plane_post()

bot.run(TOKEN)

# Free Tier Keep-Alive Server
from aiohttp import web
async def handle(request):
    return web.Response(text="Bot is running!")
app = web.Application()
app.router.add_get('/', handle)
async def start_server():
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, '0.0.0.0', 10000)
    await site.start()
@bot.event
async def on_connect():
    bot.loop.create_task(start_server())
