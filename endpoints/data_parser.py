import random
import pandas as pd
from gameplay.humanoid import Humanoid
from gameplay.enums import State
import os
import json


class DataParser(object):
    """
    Parses the input data photos and assigns their file locations to a dictionary for later access
    """

    def __init__(self, data_fp, metadata_fn = "metadata.csv"):
        """
        takes in a row of a pandas dataframe and returns the class of the humanoid in the dataframe

        data_fp : location of the folder in which the metadata csv file is located
        metadata_fn : name of the metadata csv file
        """
        metadata_fp = os.path.join(data_fp, metadata_fn)
        self.fp = data_fp
        self.df = pd.read_csv(metadata_fp)
        self.unvisited = self.df.index.to_list()
        self.visited = []

    def reset(self):
        """
        reset list of humanoids
        """
        self.unvisited = self.df.index.to_list()
        self.visited = []

    def get_random(self):
        """
        gets and returns a random humanoid object (without replacement)
        """
        if len(self.unvisited) == 0:
            raise ValueError("No humanoids remain")
        # index = random.randint(0, (len(self.unvisited)-1))  # Technically semirandom
        index = random.choice(self.unvisited)
        # h_index = self.unvisited.pop(index)
        self.unvisited.remove(index)
        self.visited.append(index)

        datarow = self.df.iloc[index]

        state, role = datarow_to_state_and_role(datarow)

        humanoid = Humanoid(fp=datarow['Filename'],
                            state=state,
                            role=role,
                            icon=datarow['IconPath'])
        return humanoid
    
    def _assign_role(self, datarow):
        """Assign a role based on the data"""
        # For now, assign roles randomly from available roles
        
        
    
    def _assign_name(self):
        """Assign a random name from the names database"""
        try:
            with open(os.path.join(self.fp, "names.json"), "r") as f:
                names_data = json.load(f)
                return random.choice(names_data["first_names"])
        except:
            return f"Survivor{random.randint(1, 1000)}"


# can be customized
def datarow_to_state_and_role(datarow):
    """
    takes in a row of a pandas dataframe and returns the class of the humanoid in the dataframe

    datarow : row of the metadata dataframe
    """
    img_icon_path = datarow['IconPath']
    img_recruit_path = datarow['Filename']
    img_class = datarow['Class']
    print(img_class)
    img_injured = datarow['Injured']
    state = ""
    role = datarow['Role']
    if img_class == 'Human':
        state = State.HEALTHY.value
        if img_injured:
            state = State.INJURED.value
    else:
        state = State.ZOMBIE.value
        if img_injured:
            state = State.CORPSE.value
    return state, role
