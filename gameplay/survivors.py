from role_stats import generate_stats
from random import choice
class Survivor():
    def __init__(self, role, medicine, morale, agriculture, technology, defense):
        
        self.role = role
        self.medicine = medicine
        self.morale = morale
        self.agriculture = agriculture
        self.technology = technology
        self.defense = defense
        self.name = choice(["John Doe", "Jane Doe", "Foo Bar", "Charles Babbage"]) # TODO: replace with actual name function

survivor_list = []


# # Testing function which generates 4 new doctor survivors:
# for i in range(4):
#     char_dict = generate_stats("doctor", 1)
#     new_survivor = Survivor("doctor", medicine=char_dict["medicine"], morale=char_dict["morale"], agriculture=char_dict["agriculture"], technology=char_dict["technology"], defense=char_dict["defense"])
#     survivor_list.append(new_survivor)
#     print(f"Name: {new_survivor.name}\nStats: {new_survivor.medicine, new_survivor.morale, new_survivor.agriculture, new_survivor.technology, new_survivor.defense}")
