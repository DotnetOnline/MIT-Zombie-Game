import json
import os
from random import randint, choice

RANDOM_STAT_LOWER_BOUND = 8 # lower bound when generating stats
RANDOM_STAT_UPPER_BOUND = 12 # upper bound when generating stats

# Get the path to the data directory relative to this file
data_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'roledata.json')
with open(data_path, "r") as f:
    character_data = json.load(f)
    
def read_character_data(role): # reads default data from the roledata.json file
    char = character_data[role]
    return char

def generate_stats(role, day):
    char_dict = {"medicine": 0, # blank stats
                 "morale": 0,
                 "agriculture": 0,
                 "technology": 0,
                 "defense": 0}
    
    char = read_character_data(role)
    stat_total = randint(RANDOM_STAT_LOWER_BOUND,RANDOM_STAT_UPPER_BOUND) + day
    char_dict[char["preferred_stat"]] = 2
    char_keys = list(char_dict.keys())
    for stat in range (stat_total):
        if randint(1,10) <= 3: # determines whether the next stat will go directly into the main stat or be randomly assigned
            char_dict[char["preferred_stat"]] += 1 # selects the preferred stat and adds one of the points
        else:
            char_dict[choice(char_keys)] += 1 # selects a random stat and adds one of the points
    return char_dict