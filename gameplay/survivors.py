from gameplay.role_stats import generate_stats
from random import choice
import json

class Survivor():
    def __init__(self, role, medicine, morale, agriculture, technology, defense, icon_path, position = "Idle"):
        
        self.role = role
        self.medicine = medicine
        self.morale = morale
        self.agriculture = agriculture
        self.technology = technology
        self.defense = defense
        self.position = position
        self.icon_path = icon_path
        self.name = Survivor.generate_name()

    def generate_name():
        """
        Generate a random name.
        """
        with open(r"data\names.json", "r") as f: # loads names.json
            name_data = json.load(f)
        first_name = choice(name_data["first_names"]) # selects a random first name from names.json
        last_name = choice(name_data["last_names"]) # selects a random last name from names.json
        full_name = f"{first_name} {last_name}" # makes them into one full name
        return full_name


survivor_list = []


# # Testing function which generates 10 random survivors:
# for i in range(10):
#     role = choice(["doctor", "fireman", "scientist", "technician", "officer"])
#     char_dict = generate_stats(role, 1)
#     new_survivor = Survivor(role, medicine=char_dict["medicine"], morale=char_dict["morale"], agriculture=char_dict["agriculture"], technology=char_dict["technology"], defense=char_dict["defense"])
#     survivor_list.append(new_survivor)
#     print(f"Name: {new_survivor.name}\nRole: {new_survivor.role.title()}\nStats: {new_survivor.medicine, new_survivor.morale, new_survivor.agriculture, new_survivor.technology, new_survivor.defense}")