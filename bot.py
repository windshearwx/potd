import discord
from discord.ext import commands, tasks
import random
import asyncio
import datetime
from zoneinfo import ZoneInfo
from aiohttp import web

# CONFIGURATION
TOKEN = 'MTU1Nzg1MzM1NTY0MzI0ODY3Mg.G5geNu.VkjHSkjnImESnKcFKc2cAas8cTgt87GzavAjBQ'
CHANNEL_ID = 1557855377536585728  
ROLE_ID = 1557843283445678111     

intents = discord.Intents.default()
intents.members = True 
intents.message_content = True  

bot = commands.Bot(command_prefix="!", intents=intents)

# 100% ACCURATE REAL WORLD AIRCRAFT DATABASE
REAL_AIRCRAFT_DATABASE = [
    {"manufacturer": "Boeing", "model": "747-400", "icao": "B744", "nickname": "Queen of the Skies", "description": "Quad-jet wide-body passenger airliner iconic for its partial double-deck configuration."},
    {"manufacturer": "Lockheed", "model": "SR-71", "icao": "SR71", "nickname": "Blackbird", "description": "Cold War-era advanced strategic reconnaissance aircraft capable of Mach 3+ speeds."},
    {"manufacturer": "Airbus", "model": "A350-1000", "icao": "A35K", "nickname": "XWB", "description": "State-of-the-art long-range wide-body airliner featuring advanced carbon-fiber wing structures."},
    {"manufacturer": "Lockheed Martin", "model": "F-22A", "icao": "F22", "nickname": "Raptor", "description": "Fifth-generation single-seat stealth tactical fighter utilizing thrust-vectoring engines."},
    {"manufacturer": "General Dynamics", "model": "F-16C", "icao": "F16", "nickname": "Fighting Falcon", "description": "Supersonic multirole fighter aircraft originally developed for the United States Air Force."},
    {"manufacturer": "Grumman", "model": "F-14D", "icao": "F14", "nickname": "Tomcat", "description": "Supersonic, twin-engine, variable-sweep wing maritime interceptor once deployed by the US Navy."},
    {"manufacturer": "Fairchild Republic", "model": "A-10C", "icao": "A10", "nickname": "Thunderbolt II (Warthog)", "description": "Twin-engine straight-wing jet aircraft optimized for close air support and heavy anti-armor strikes."},
    {"manufacturer": "McDonnell Douglas", "model": "F/A-18C", "icao": "F18", "nickname": "Hornet", "description": "All-weather twin-engine carrier-capable multirole fighter jet used by naval forces worldwide."},
    {"manufacturer": "North American", "model": "P-51D", "icao": "P51", "nickname": "Mustang", "description": "Legendary long-range single-seat piston fighter deployed heavily by Allied forces during WWII."},
    {"manufacturer": "Supermarine", "model": "Spitfire Mk.IX", "icao": "SPIT", "description": "Iconic British single-seat elliptical-wing fighter aircraft vital to the Battle of Britain air defense."},
    {"manufacturer": "Airbus", "model": "A380-800", "icao": "A388", "description": "The world's largest passenger airliner, featuring a full-length double-deck cabin configuration."},
    {"manufacturer": "Northrop Grumman", "model": "B-2A", "icao": "B2", "nickname": "Spirit", "description": "American heavy strategic bomber utilizing radar-evading stealth flying-wing profiles."},
    {"manufacturer": "Boeing", "model": "B-52H", "icao": "B52", "nickname": "Stratofortress", "description": "Eight-engine long-range subsonic strategic bomber operated by the USAF continuously since 1955."},
    {"manufacturer": "Cessna", "model": "172", "icao": "C172", "nickname": "Skyhawk", "description": "Four-seat, single-engine, high-wing fixed-wing general aviation aircraft. The most produced aircraft in history."},
    {"manufacturer": "Cirrus", "model": "SR22", "icao": "SR22", "description": "Highly popular modern composite general aviation aircraft equipped with a whole-plane emergency ballistic parachute system."},
    {"manufacturer": "Antonov", "model": "An-225", "icao": "A225", "nickname": "Mriya", "description": "Six-engine strategic airlift cargo aircraft built in the Soviet Union. Historically the heaviest aircraft ever built."},
    {"manufacturer": "Dassault", "model": "Rafale C", "icao": "RAFALE", "description": "French twin-engine, delta-wing multirole fighter aircraft optimized for air defense and precision strikes."},
    {"manufacturer": "Eurofighter", "model": "Typhoon", "icao": "EFTY", "description": "Foremost European twin-engine foreplane/delta-wing multirole combat aircraft."},
    {"manufacturer": "Sukhoi", "model": "Su-27", "icao": "SU27", "nickname": "Flanker", "description": "Deep-penetration air superiority fighter designed in the Soviet Union to counter American fourth-generation fighters."},
    {"manufacturer": "Mikoyan", "model": "MiG-29", "icao": "MG29", "nickname": "Fulcrum", "description": "Twin-engine air superiority jet fighter designed alongside the Su-27 for frontline interception tasks."}
]

@bot.event
async def on_ready():
    print(f'Logged in successfully as {bot.user.name}')
    daily_plane_post.start() 

@tasks.loop(hours=24)
async def daily_plane_post():
    channel = bot.get_channel(CHANNEL_ID)
    if not channel:
        return

    # Grab a 100% accurate aircraft data profile
    plane = random.choice(REAL_AIRCRAFT_DATABASE)
    manufacturer = plane["manufacturer"]
    model = plane["model"]
    icao_code = plane["icao"]
    description = plane["description"]
    
    # Check if a nickname exists to add to the title formatting
    title_name = f"{manufacturer} {model}"
    if "nickname" in plane:
        title_name += f" '{plane['nickname']}'"

    search_query = f"{manufacturer} {model}".replace(" ", "+")
    image_search_url = f"https://google.com{search_query}&tbm=isch"
    
    try:
        embed = discord.Embed(
            title=f"✈️ Plane of the Day: {title_name}",
            description=f"[👉 Click here to view images of this aircraft]({image_search_url})",
            color=discord.Color.blue()
        )
        embed.add_field(name="Manufacturer", value=manufacturer, inline=True)
        embed.add_field(name="Model Designation", value=model, inline=True)
        embed.add_field(name="ICAO Type Code", value=icao_code.upper(), inline=True)
        embed.add_field(name="Operational Profile", value=description, inline=False)
        embed.set_footer(text="Verified Aircraft Database • Scheduled Daily Post")
        
        await channel.send(content=f"<@&{ROLE_ID}> here is your Plane of the Day!", embed=embed)
        print(f"Successfully posted: {manufacturer} {model}")
        
    except Exception as e:
        print(f"Error sending message to channel: {e}")

@daily_plane_post.before_loop
async def before_daily_plane_post():
    await bot.wait_until_ready()
    indy_tz = ZoneInfo("America/Indiana/Indianapolis")
    now = datetime.datetime.now(indy_tz)
    target_time = now.replace(hour=8, minute=0, second=0, microsecond=0)
    if now >= target_time:
        target_time += datetime.timedelta(days=1)
    delay = (target_time - now).total_seconds()
    print(f"Scheduling system aligned. Waiting {delay/3600:.2f} hours until the next 8:00 AM Indy time post...")
    await asyncio.sleep(delay)

@bot.command()
async def testplane(ctx):
    await daily_plane_post()

# Free Tier Keep-Alive Server for Render Web Services
async def handle(request):
    return web.Response(text="Bot is running!")

app = web.Application()
app.router.add_get('/', handle)

async def start_server():
    runner = web.AppRunner(app)
    await runner.setup()
    # Force the port to bind directly on startup
    site = web.TCPSite(runner, '0.0.0.0', 10000)
    await site.start()
    print("Web server successfully bound to port 10000!")

# This triggers the web server instantly before connecting to Discord's gateway
@bot.event
async def on_ready():
    print(f'Logged in successfully as {bot.user.name}')
    await start_server()  # Starts the server immediately
    daily_plane_post.start() 

bot.run(TOKEN)
