import json
from random import randint, choice

RANDOM_STAT_LOWER_BOUND = 8 # lower bound when generating stats
RANDOM_STAT_UPPER_BOUND = 12 # upper bound when generating stats

with open(r"data\roledata.json", "r") as f:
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
        if randint(1,10) > 7:
            char_dict[char["preferred_stat"]] += 1
        else:
            char_dict[choice(char_keys)] += 1
    return char_dict
