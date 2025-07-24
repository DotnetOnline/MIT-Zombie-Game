from gameplay.scorekeeper import ScoreKeeper
from ui_elements.management import Managment
from gameplay.survivors import Survivor, survivor_list
from gameplay.enums import ActionCost, ActionState, State
from gameplay.role_stats import generate_stats     

# Medicine upgrades
def upgrade_basic_medicine(management, scorekeeper):
    """Basic Medical Training: 0.5% less infection chance"""
    pass

def upgrade_advanced_medicine(management, scorekeeper):
    """Advanced Medical Care: 1% less infection chance"""
    pass

def upgrade_medical_expert(management, scorekeeper):
    """Medical Expert: 2% less infection chance"""
    pass

def upgrade_master_medic(management, scorekeeper):
    """Master Medic: 5% less infection chance"""
    pass

# Technology upgrades
def upgrade_basic_mechanics(management, scorekeeper):
    """Basic Mechanics: Van uses 10% less fuel"""
    scorekeeper.shift_len = int(scorekeeper.shift_len * 1.1)

def upgrade_fuel_efficiency(management, scorekeeper):
    """Fuel Efficiency Upgrade: Van uses 25% less fuel"""
    scorekeeper.save_cost *= 0.75
    scorekeeper.skip_cost *= 0.75
    scorekeeper.scram_cost *= 0.75
    scorekeeper.squish_cost *= 0.75

def upgrade_van_capacity_1(management, scorekeeper):
    """Van Seating Upgrade: +2 van seats"""
    scorekeeper.capacity += 2

def upgrade_fuel_tank_upgrade(management, scorekeeper):
    """Extended Fuel Tank: +50% fuel tank capacity"""
    scorekeeper.shift_len = int(scorekeeper.shift_len * 1.5)

def upgrade_van_capacity_2(management, scorekeeper):
    """Van Interior Redesign: +3 more van seats (total +5)"""
    scorekeeper.capacity += 3   
    

def upgrade_solar_charging(management, scorekeeper):
    """Solar Charging System: Van slowly regenerates fuel when parked"""
    print("You cant park so it doesnt work")
    

def upgrade_turbo_engine(management, scorekeeper):
    """Turbo Engine Upgrade: Van moves 30% faster between locations"""
    scorekeeper.save_cost *= 0.7
    scorekeeper.skip_cost *= 0.7
    scorekeeper.scram_cost *= 0.7
    scorekeeper.squish_cost *= 0.7
    pass

def upgrade_van_capacity_3(management, scorekeeper):
    """Maximum Capacity Mod: +5 more van seats (total +10)"""
    pass
    scorekeeper.capacity += 5

def upgrade_hybrid_system(management, scorekeeper):
    """Hybrid Power System: Van uses 50% less fuel and moves faster"""
    scorekeeper.save_cost *= 0.5
    scorekeeper.skip_cost *= 0.5
    scorekeeper.scram_cost *= 0.5
    scorekeeper.squish_cost *= 0.5

def upgrade_van_master(management, scorekeeper):
    """Van Master Engineer: Van uses no fuel and carries unlimited passengers"""
    scorekeeper.save_cost = 0
    scorekeeper.skip_cost = 0
    scorekeeper.scram_cost = 0
    scorekeeper.squish_cost = 0
    

# Agriculture upgrades
def upgrade_basic_farming(management, scorekeeper):
    """Basic Farming: +20 food storage capacity"""
    management.max_food_storage += 20

def upgrade_advanced_farming(management, scorekeeper):
    """Advanced Agriculture: +50 food storage capacity"""
    management.max_food_storage += 30

def upgrade_master_farmer(management, scorekeeper):
    """Master Farmer: +100 food storage capacity"""
    management.max_food_storage += 50

# Defense upgrades
def upgrade_basic_defense(management, scorekeeper):
    """Basic Defense: 10% less zombie encounters"""
    pass

def upgrade_fortification(management, scorekeeper):
    """Base Fortification: 20% less zombie encounters"""
    pass

def upgrade_defense_master(management, scorekeeper):
    """Defense Master: 35% less zombie encounters"""
    pass

# Morale upgrades
def upgrade_basic_morale(management, scorekeeper):
    """Community Spirit: 5% faster work completion"""
    management.food_per_agriculture = 1.05  # Increase food production rate by 5%

def upgrade_high_morale(management, scorekeeper):
    """High Morale: 10% faster work completion"""
    management.food_per_agriculture = 1.10  # Increase food production rate by 10%

def upgrade_morale_master(management, scorekeeper):
    """Morale Master: 20% faster work completion"""
    management.food_per_agriculture = 1.20  # Increase food production rate by 20%

# Combination upgrades
def upgrade_medtech(management, scorekeeper):
    """Medical Technology: Advanced medical equipment, 2% less infection"""
    pass

def upgrade_tactical_medicine(management, scorekeeper):
    """Tactical Medicine: Field medic abilities, heal during combat"""
    pass

def upgrade_sustainable_farming(management, scorekeeper):
    """Sustainable Farming: +1 food per day per agriculture, automated systems"""
    management.food_per_agriculture = 2  # Increase food production rate by 1 per agriculture

def upgrade_morale_boost_farming(management, scorekeeper):
    """Happy Farming: Farming increases morale by 1 daily"""
    management.morale_boost_farming = True

def upgrade_defensive_medicine(management, scorekeeper):
    """Combat Medic Training: Medics can fight while healing but oh no it does not work since legally medics cant hold guns"""
    pass

# Legendary upgrades
def upgrade_legendary_leader(management, scorekeeper):
    """Legendary Leader: All bonuses +50%, legendary status"""
    pass

def upgrade_apocalypse_survivor(management, scorekeeper):
    """Apocalypse Survivor: Immunity to infections, unlimited resources"""
    pass

def upgrade_civilization_rebuilder(management, scorekeeper):
    """Civilization Rebuilder: Can rebuild civilization, ultimate victory"""
    pass

# GOD upgrade
def upgrade_become_god(management, scorekeeper):
    """Become God: Omnipotence, omniscience, really good at parties"""
    print('This does nothing you wasted your time')
    pass 
