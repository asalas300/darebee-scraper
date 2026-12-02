#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Thu May 14 01:09:02 2026

@author: adrian
"""
#using selenium bc the change in website structure doesnt allow for basic scraping
#we need to wait for the site to load the java script stuff then scrape!!!!!
import json
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.chrome.options import Options

from bs4 import BeautifulSoup
import requests
import time
import re

url = f'https://darebee.com/workout.html#'
header_spoof = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/89.0.4389.12 Safari/537.36'
}

browser_options = Options()

browser_options.add_argument('--headless')

browser_options.add_argument("--window-size=400,600")
browser_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")


'''
notes:
images are stored in an easy to read way:
    
    base url: https://darebee.com/images/workouts/{INSERT WORKOUT NAME HERE, OMIT SPACES AND NON ABC CHARACTERS}-workout.jpg=
    append (-intro) after the term (workout) to grab the smaller version of the image
    
things to do:
    
    make a quick program to interact with json, filter by key in dict
    
    
    fix youtube indexing, does not save properly. cant tell key yt vid to save a link from yt vid list at index i
     orc DONE!!!!!
     in the case that the workout did not have the workout, i had to fill in the work out tag in the workout dict 
     with 'no video link' to keep indexing valid
     
     figure out a way to go through the pages, the pages are not indexed in the web url as before, have to
     interact with java script to go thru pages (maybe learn how to spoof button clicks with selenium?) DONE
     
     finds a next button, clicks it. if there is no more next button, loop ends
     
     
     
     
     
    
    '''
def checkConnection(url):
    
    
    response = requests.get(url, headers = header_spoof)

    if response.status_code == 200:
        print('access granted, ', response)
        
    else:
        print('unable to acccess site, ', response)
        
   
        
        
    return response
    
    
    
#to grab .html link to workouts on specified page
def scrapeWorkoutLinks(driver):
    #need to set response to json url instead of base website url
    
 
    
    #making browser, runs a temp chrome tab
    print('browser spoofing time')
    
    #opens chome tab with specified browser settings
    '''
    driver = webdriver.Chrome(options = browser_options)
    
    
    #actually opens url in chrome tab
    driver.get(url)
    time.sleep(3)
    '''
    
    html_data = driver.page_source
    
    
    
    
    
    
    soup = BeautifulSoup(html_data, 'html.parser')
    
    print(soup)
    
    workout_cards = soup.find_all('a', class_= 'wf-card')
    
    print(workout_cards)
    print(len(workout_cards))
    
   
    
    workout_urls= []

    for card in workout_cards:
        workout_url = card.get('href')
        print("\n\nlink found: ", workout_url)
         
        workout_urls.append(workout_url)
        
    
    print('made list of links of workout pages. total workouts scraped: ' , len(workout_urls))
        
    
    
    
    
    
    #so we dont hve the browser just open lol
    
    time.sleep(.5)
    return workout_urls
    
#when we get a page thats valid, we gonna scrape the details 
#(image of workout, intensity, muscle group, etc+)     
def pageScrape(workout_urls):
    
    scrape_timer = 0
    
    
    
   
    
    #list of dictionaries that have the info of the workout
    #has names, focus, muscles, youtube tutorial, etc. from site scraped
    #list of workouts, master img list and video list are all indexed the same
    
    master_img_list = []
    list_of_workouts = []
    video_tutorials = []
    
    
    
    
    
    
        
    for url in workout_urls:
        print("checking this url: ", url)
      
        response = checkConnection(url)
        soup = BeautifulSoup(response.text, 'html.parser')
    
        site_images = soup.find_all('img')
        
        master_img_list.append(site_images)
        
        print(site_images)
        
        try:
            #looks at iframe, and checks if it from youtube
            video_element = soup.find('iframe', src=lambda s: s and 'youtube.com' in s)
            print('trying this vid element: ', video_element)
            src = video_element['src']
            if video_element:
                
                #https://www.youtube.com/embed/_nINEwM0nmw?
                match = re.search(r'embed/(.*?)\?', src)            
                vid_id = match.group(1)
               
                
                #https://www.youtube.com/watch?v=(insert id here)
                yt_link = f'https://www.youtube.com/watch?v={vid_id}'
                print('youtube vid found!: ', yt_link) 
                
                video_tutorials.append(yt_link)
                print('vid added to master vid list, list size: ', len(video_tutorials))
                time.sleep(scrape_timer * 5)
            
                
                
        except TypeError:
            print('no video to scrape')
            video_tutorials.append('no workout video found')
            time.sleep(scrape_timer * 5)

        
    
   
    #the master img list is indexed the same as workout_urls, so master_img_list[i] belongs to workout_urls[i]
    #so we can find the workout url without verifying
    for i in range( len(master_img_list)):
    
        print('\n--------new page--------\n checking: ', )
        
        for img in master_img_list[i]:
       
            src = img.get('src')
            
           
            #workout.jpg is in both the muscle pics and workout image, gotta filter if its a muscle pic or otherwise
            #we can assume that if it does not have /muscles/, it must be a workout pic
            if 'workout.jpg' in src:
                if '/muscles/' in src:
                    print('found muscles! src: ', src)
                    print('\n\n')
                    muscles_used = src
                   
                    
                    
                    time.sleep(scrape_timer)
                    
                    #must be thge workout pic itself
                else:
                    print('\nfound workout! src: ', img.get('src'))
                    print('\n\n')
                    
                    match = re.search(r'/workouts/(.*?)\.jpg', src)
                    
                    workout_name = match.group(1)
                    workout_name = workout_name.replace('-', ' ')
                    
                    workout_image = src
                    
                    
                    print('workout name: ', workout_name)
                    time.sleep(scrape_timer)
                    
            
            #<img src="/images/infobox/difficulty-2.jpg" alt="">
            if '/images/infobox/difficulty' in src:
                
                match = re.search(r'difficulty-(.*?)\.jpg', src)
                
                difficulty = match.group(1)
                print('found difficulty!: ', difficulty)
                
                time.sleep(scrape_timer)
            
            #<img src="/images/infobox/focus-lowerbody.jpg" alt="">
            if '/images/infobox/focus' in src:
                match = re.search(r'focus-(.*?)\.jpg', src)
                
                focus = match.group(1)
                print('found focus!: ', focus)
                
                time.sleep(scrape_timer)
                
             #<img src="/images/infobox/type-strength.jpg" alt="">   
            if '/images/infobox/type' in src:
                match = re.search(r'type-(.*?)\.jpg', src)
                
                workout_type = match.group(1)
                print('found type!: ', workout_type)
                
                time.sleep(scrape_timer)
            
                
        print('index: ', i)  
        individual_workout_entry = {
            'name': workout_name,
            'link': workout_urls[i],
            'muscles_used': muscles_used,
            'workout_image': workout_image,
            'difficulty': difficulty,
            'focus': focus,
            'type': workout_type,
            'yt_vid' : video_tutorials[i]
            }
        
        #print('youtube video #' , i, video_tutorials[i])
        print('youtube video', video_tutorials, '\n len ', len(video_tutorials))

        
        
        
        print('this is the profile for the', individual_workout_entry['name'])
        print(individual_workout_entry)
        
        print('video: ', individual_workout_entry['yt_vid'])
        
        list_of_workouts.append(individual_workout_entry)
        
        print('workout added to list of workouts!')
        time.sleep(scrape_timer * 3)
                
            
        #done with the scraping of the html of the workout page, now return the workout_list as a list of dict
    return list_of_workouts


'''
for next page, it needs to use the pagescrape func until it reaches to a point where theres no pages, so it needs
to append each pages scrape to one master list to have on big list of all publically available workouts
'''
#recursive function to go through all pages in darebee, finding all workouts and indexing them
def goThroughAllPages(driver, master_list):
    
    #opens chome tab with specified browser settings
    
    
    
    #actually opens url in chrome tab
    
    
    wk_urls = []
    wk_urls.append(scrapeWorkoutLinks(driver))

    print('recived wk urls!')
    
    
    
    
    #finds a button obj with string NEXT, using selenium to click it
    
    try:
        sel_button = driver.find_element(By.XPATH, "//button[text()='NEXT']")
    
    #driver2 = driver
    
    except NoSuchElementException:
        print("no next button found ")
        sel_button = False

    
    if sel_button:
        print('found next button, clicking...')
        sel_button.click()
        time.sleep(.25)
        
        return goThroughAllPages(driver, master_list)
    else:
        print('no next button found, closing driver, putting WKs in data and returning it: ')
        driver.quit()
        
        for page in wk_urls:
            print(' len of master_list: ', len(master_list))
            
            time.sleep(5)
            temp = pageScrape(page)
            print('-----------------------------------------', temp)
            master_list.extend(temp)
            
            
        
        return master_list

        
    
        

    
   
    
        
        

   
  
    

        

    #print(soup.find_all('ul'))

driver = webdriver.Chrome(options = browser_options)
driver.get(url)
print('getting main url w driver')
time.sleep(1)
temp_master_list = []
super_list = goThroughAllPages(driver, temp_master_list)

# Iterate through the returned list of dictionaries
print(super_list, "length: ", len(super_list))
for workout in super_list:
    print(f"\n{'--- Workout Details ---':^30}")
    for key, value in workout.items():
        print(f"{key.replace('_', ' ').title():<15}: {value}")
        
#makes json, so we can have the data after running it
print(len(super_list))
with open('wk_data.json', 'w', encoding='utf-8') as json_file:
    
 
    json.dump(super_list, json_file, indent=4)

print("Data successfully written to wk_data.json!")




print('rprogram done :D')
