from gameplay.scorekeeper import ScoreKeeper
from ui_elements.management import Managment
from gameplay.survivors import Survivor, survivor_list
from gameplay.enums import ActionCost, ActionState, State
from gameplay.role_stats import generate_stats     

# Medicine upgrades
def upgrade_basic_medicine(management, scorekeeper):
    management._medical_event_reduction = getattr(management, '_medical_event_reduction', 0) + 0.005

def upgrade_advanced_medicine(management, scorekeeper):
    management._medical_event_reduction = getattr(management, '_medical_event_reduction', 0) + 0.01

def upgrade_medical_expert(management, scorekeeper):
    management._medical_event_reduction = getattr(management, '_medical_event_reduction', 0) + 0.02

def upgrade_master_medic(management, scorekeeper):
    management._medical_event_reduction = getattr(management, '_medical_event_reduction', 0) + 0.05

# Technology upgrades
def upgrade_basic_mechanics(management, scorekeeper):
    scorekeeper.save_cost *= 0.9
    scorekeeper.skip_cost *= 0.9
    scorekeeper.scram_cost *= 0.9
    scorekeeper.squish_cost *= 0.9

def upgrade_fuel_efficiency(management, scorekeeper):
    scorekeeper.save_cost *= 0.75
    scorekeeper.skip_cost *= 0.75
    scorekeeper.scram_cost *= 0.75
    scorekeeper.squish_cost *= 0.75

def upgrade_van_capacity_1(management, scorekeeper):
    scorekeeper.capacity += 2

def upgrade_fuel_tank_upgrade(management, scorekeeper):
    scorekeeper.shift_len = int(scorekeeper.shift_len * 1.5)

def upgrade_van_capacity_2(management, scorekeeper):
    scorekeeper.capacity += 3


def upgrade_solar_charging(management, scorekeeper):
    management._solar_charging = True
    

def upgrade_turbo_engine(management, scorekeeper):
    scorekeeper.save_cost *= 0.7
    scorekeeper.skip_cost *= 0.7
    scorekeeper.scram_cost *= 0.7
    scorekeeper.squish_cost *= 0.7
    pass

def upgrade_van_capacity_3(management, scorekeeper):
    scorekeeper.capacity += 5

def upgrade_hybrid_system(management, scorekeeper):
    scorekeeper.save_cost *= 0.5
    scorekeeper.skip_cost *= 0.5
    scorekeeper.scram_cost *= 0.5
    scorekeeper.squish_cost *= 0.5

def upgrade_van_master(management, scorekeeper):
    scorekeeper.save_cost = 0
    scorekeeper.skip_cost = 0
    scorekeeper.scram_cost = 0
    scorekeeper.squish_cost = 0
    scorekeeper.capacity = 999
    

# Agriculture upgrades
def upgrade_basic_farming(management, scorekeeper):
    management.max_food_storage += 20

def upgrade_advanced_farming(management, scorekeeper):
    management.max_food_storage += 30

def upgrade_master_farmer(management, scorekeeper):
    management.max_food_storage += 50
    management._agriculture_event_reduction = getattr(management, '_agriculture_event_reduction', 0) + 0.15

# Defense upgrades
def upgrade_basic_defense(management, scorekeeper):
    management._defense_event_reduction = getattr(management, '_defense_event_reduction', 0) + 0.10

def upgrade_fortification(management, scorekeeper):
    management._defense_event_reduction = getattr(management, '_defense_event_reduction', 0) + 0.20

def upgrade_defense_master(management, scorekeeper):
    management._defense_event_reduction = getattr(management, '_defense_event_reduction', 0) + 0.35

# Morale upgrades
def upgrade_basic_morale(management, scorekeeper):
    management.food_per_agriculture = max(getattr(management, 'food_per_agriculture', 1), 1.05)

def upgrade_high_morale(management, scorekeeper):
    management.food_per_agriculture = max(getattr(management, 'food_per_agriculture', 1), 1.10)

def upgrade_morale_master(management, scorekeeper):
    management.food_per_agriculture = max(getattr(management, 'food_per_agriculture', 1), 1.20)

# Combination upgrades
def upgrade_medtech(management, scorekeeper):
    management._medical_event_reduction = getattr(management, '_medical_event_reduction', 0) + 0.02

def upgrade_tactical_medicine(management, scorekeeper):
    management.tactical_medicine = True

def upgrade_sustainable_farming(management, scorekeeper):
    management.food_per_agriculture = max(getattr(management, 'food_per_agriculture', 1), 2)
    management._sustainable_farming = True

def upgrade_morale_boost_farming(management, scorekeeper):
    management.morale_boost_farming = True

def upgrade_defensive_medicine(management, scorekeeper):
    management._medical_event_severity_reduction = getattr(management, '_medical_event_severity_reduction', 0) + 0.10

# Legendary upgrades
def upgrade_legendary_leader(management, scorekeeper):
    management.max_food_storage = int(management.max_food_storage * 1.5)
    scorekeeper.capacity = int(scorekeeper.capacity * 1.5)
    management._legendary_leader = True
    for s in management.get_all_survivors():
        s.medicine = int(s.medicine * 1.5)
        s.morale = int(s.morale * 1.5)
        s.agriculture = int(s.agriculture * 1.5)
        s.technology = int(s.technology * 1.5)
        s.defense = int(s.defense * 1.5)

def upgrade_apocalypse_survivor(management, scorekeeper):
    management._immune_to_infection = True
    management.max_food_storage = 9999
    management.total_food_storage = 9999
    management._is_god = True
    management._morale_cost_reduction = 999
    scorekeeper.capacity = 999

def upgrade_civilization_rebuilder(management, scorekeeper):
    management._is_god = True
    management._immune_to_infection = True
    management.max_food_storage = 99999
    management.total_food_storage = 99999
    management._morale_cost_reduction = 9999
    scorekeeper.capacity = 9999

# GOD upgrade
def upgrade_become_god(management, scorekeeper):
    management._is_god = True 
