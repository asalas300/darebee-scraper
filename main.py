

import time
import json
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

# Import  custom functions from darebeefunctions.py
from darebeefunctions import goThroughAllPages

url = 'https://darebee.com/workout.html#'

browser_options = Options()
browser_options.add_argument('--headless')
browser_options.add_argument("--window-size=400,600")
browser_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")



try:
    if __name__ == "__main__":
        driver = webdriver.Chrome(options=browser_options)
        driver.get(url)
        
        print('getting main url w driver')
        time.sleep(1)
        
        temp_master_list = []
        super_list = goThroughAllPages(driver, temp_master_list)

        # Iterate through the returned list of dictionaries
        print('printing super list: ')
        print(super_list)
        for workout in super_list:
            print(f"\n{'--- Workout Details ---':^30}")
            for key, value in workout.items():
                print(f"{key.replace('_', ' ').title():<15}: {value}")

        # Write output to JSON
        with open('workouts_data.json', 'w', encoding='utf-8') as json_file:
            json.dump(super_list, json_file, indent=4)

        print("\nData successfully written to workouts_data.json!")
        print('rprogram done :D')
    
except Exception as e:
    print(f'error has occurred: {e}')
    
finally:
    print('driver quitting...')
    driver.quit()
    print('driver ded!')



with open('workouts_data.json', 'r') as file: 
    data = json.load(file)
    
    

    
    
