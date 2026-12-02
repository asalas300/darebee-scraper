import time
import re
import requests
from bs4 import BeautifulSoup
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException, TimeoutException # Added TimeoutException
from selenium.webdriver.support.ui import WebDriverWait # Added for explicit waits
from selenium.webdriver.support import expected_conditions as EC # Added for expected conditions


header_spoof = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/89.0.4389.12 Safari/537.36'
}

def checkConnection(url):
    response = requests.get(url, headers = header_spoof)

    if response.status_code == 200:
        print('access granted, ', response)
    else:
        print('unable to acccess site, ', response)
        
    return response
    
#to grab .html link to workouts on specified page
def scrapeWorkoutLinks(driver):
    #making browser, runs a temp chrome tab
    print('browser spoofing time')
    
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
    
    # Keeping this slight sleep intact as a courtesy break for browser context/UI before thread returns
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
        
        # Setting defaults to prevent UnboundLocalError
        workout_name = "N/A"
        workout_image = "N/A"
        muscles_used = "N/A"
        difficulty = "N/A"
        focus = "N/A"
        workout_type = "N/A"
        
        for img in master_img_list[i]:
       
            src = img.get('src')
            if not src:
                continue
            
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
        
        print('youtube video', video_tutorials, '\n len ', len(video_tutorials))

        print('this is the profile for the', individual_workout_entry['name'])
        print(individual_workout_entry)
        
        print('video: ', individual_workout_entry['yt_vid'])
        
        list_of_workouts.append(individual_workout_entry)
        
        print('workout added to list of workouts!')
        time.sleep(scrape_timer * 3)
                
    #done with the scraping of the html of the workout page, now return the workout_list as a list of dict
    return list_of_workouts

#recursive function to go through all pages in darebee, finding all workouts and indexing them
page_counter = 0
def goThroughAllPages(driver, master_list, page_counter = 0, wk_urls = []):
    
   
    wk_urls.append(scrapeWorkoutLinks(driver))

    print('recived wk urls!')
    print('this is page # ', page_counter)
    page_counter = page_counter + 1
    
    # Using Explicit Waits to wait until the NEXT button is dynamically clickable
    try:
        # Wait up to 7 seconds for the button to appear and become interactive
        sel_button = WebDriverWait(driver, 7).until(
            EC.element_to_be_clickable((By.XPATH, "//button[text()='NEXT']"))
        )
    except (NoSuchElementException, TimeoutException):
        print("no next button found within the time limit.")
        sel_button = False

    if sel_button:
        print('found next button, clicking...')
        sel_button.click()
        
        return goThroughAllPages(driver, master_list, page_counter)
    else:
        print('no next button found, closing driver, putting WKs in data and returning it: ')
        
        
        for page in wk_urls:
            temp = pageScrape(page)
            print('-----------------------------------------', temp)
            master_list.extend(temp)
            
        return master_list
    
    
    
def filterWorkouts(master_workouts, criteria)