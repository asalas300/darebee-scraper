import json

def printWorkout(workout):
    """
    Neatly prints all elements of a DAREBEE workout entry dictionary.
    """
    # Create a clean header using the workout name
    print(f"\n{'='*40}")
    print(f" WORKOUT: {workout.get('name', 'Unknown').upper()}")
    print(f"{'='*40}")
    
    # Define the keys we want to loop through and their user-friendly labels
    labels = {
        'difficulty': 'Difficulty Level',
        'focus': 'Body Focus',
        'type': 'Workout Type',
        'link': 'DAREBEE Link',
        'workout_image': 'Image URL',
        'yt_vid': 'YouTube Video'
    }
    
    # 1. Print the core workout metadata
    for key, label in labels.items():
        value = workout.get(key, 'N/A')
        print(f"  * {label:<18}: {value}")
        
    # 2. Print muscles used (handles strings or lists cleanly)
    muscles = workout.get('muscles_used', 'N/A')
    if isinstance(muscles, list):
        # If it's a list, join them into a clean comma-separated string
        muscles_str = ", ".join(muscles) W
    else:
        muscles_str = muscles
        
    print(f"  * Muscles Target     : {muscles_str}")
    print(f"{'='*40}\n")

#json is a LIST of DICTIONARIES

'''

format of each element: 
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
'''
with open('workouts_data.json', 'r') as file:
    data = json.load(file)
    

print('all workouts with diff lvl 1: ')
counter = 0
for element in data:
    if element['difficulty'] == '1':
       counter += 1
       print(element['name'], counter)
       
       
print(len(data))