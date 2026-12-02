#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Thu Jul  9 16:36:46 2026

@author: adrian
"""
#allows python to nest event loop inside eventloop
#by default, python doesnt like running code out of sqnce
import nest_asyncio
nest_asyncio.apply()

import random
import json

#importing discord stuff
import discord 
from discord.ext import commands

def workoutEmbed(workout):
    embed = discord.Embed(
        title = workout['name'].upper(),
        color = discord.Color.red(),
        url = workout['link']
        )
    embed.set_image(url = og_link + workout['workout_image'])
    return embed


with open('workouts_data.json', 'r') as file: 
    master_workout = json.load(file)
    
    
try: 
    with open('token.txt', 'r') as token:
        TOKEN = token.read()
    
except FileNotFoundError:
    print('token file not found ')
    

og_link = 'https://darebee.com/'

intents= discord.Intents.default()

intents.message_content = True
    
client = discord.Client(intents = intents)

class MyBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix= "s!", intents = intents)
        
    async def on_ready(self):
        print(f'{bot.user} has connected to discord!!!!!!')
        try:
            #registers slash commands on all servers
            synced = await self.tree.sync()
            print(f'synced{len(synced)} commands successfully')
            
        except Exception as e:
            print(f"faild to sync commands: {e}")

bot = MyBot()

    
    
@bot.tree.command(name="ping", description = "pings bot to test")
async def ping(interaction: discord.Interaction):
    #use interaction.response for slash commands
    #ephemeral means only the user calling the command can see it
    await interaction.response.send_message("pong", ephemeral = True)

    
@bot.tree.command(name="random_workout", description = "spits random workout")
async def randomWorkout(interaction: discord.Interaction):
    
    rand_workout = master_workout[random.randint(0, len(master_workout) - 1)]
    
    embedded_workout = workoutEmbed(rand_workout)
    await interaction.response.send_message(content = "work those mooscles!!!", embed = embedded_workout)
    
    
bot.run(TOKEN)
    
    
    