from gameplay.role_stats import generate_stats
from random import choice
import json
import os

class Survivor():
    def __init__(self, profession, medicine, morale, agriculture, technology, defense, icon_path=None, position="Idle"):
        self.profession = profession  # Doctor, Officer, etc.
        self.position = position      # Idle, Social Center, etc.
        self.medicine = medicine
        self.morale = morale
        self.agriculture = agriculture
        self.technology = technology
        self.defense = defense
        self.icon_path = icon_path
        self.name = Survivor.generate_name()
        self.is_new_recruit = True  # Protects from events on first day

    def is_healthy(self):
        return self.profession not in ["Zombie", "Corpse"] and "injured" not in self.profession.lower()

    def is_injured(self):
        return "injured" in self.profession.lower()

    def is_zombie(self):
        return self.profession == "Zombie"

    def is_corpse(self):
        return self.profession == "Corpse"

    def generate_name():
        """
        Generate a random name.
        """
        # Get the path to the data directory relative to this file
        names_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'names.json')
        with open(names_path, "r") as f:
            name_data = json.load(f)
        first_name = choice(name_data["first_names"])
        last_name = choice(name_data["last_names"])
        full_name = f"{first_name} {last_name}"
        return full_name

survivor_list = []


# # Testing function which generates 10 random survivors:
# for i in range(10):
#     role = choice(["doctor", "fireman", "scientist", "technician", "officer"])
#     char_dict = generate_stats(role, 1)
#     new_survivor = Survivor(role, medicine=char_dict["medicine"], morale=char_dict["morale"], agriculture=char_dict["agriculture"], technology=char_dict["technology"], defense=char_dict["defense"])
#     survivor_list.append(new_survivor)
#     print(f"Name: {new_survivor.name}\nRole: {new_survivor.role.title()}\nStats: {new_survivor.medicine, new_survivor.morale, new_survivor.agriculture, new_survivor.technology, new_survivor.defense}")