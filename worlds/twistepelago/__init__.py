from worlds.AutoWorld import WebWorld, World
from BaseClasses import Tutorial, Item, ItemClassification, Location, Region
from .Options import TwistepelagoOptions
import json
from worlds.generic.Rules import set_rule
from typing import Dict, Any, Optional

class TwistepelagoWeb(WebWorld):
    tutorials = [
        Tutorial(
            "Multiworld Setup Guide",
            "A guide to setting up Twistepelago. This guide covers single-player, multiworld, and website.",
            "English",
            "setup_en.md",
            "setup/en",
            ["Spineraks"],
        )
    ]

class TwistepelagoLocation(Location):
    game: str = "Twistepelago"

    def __init__(self, player: int, name: str, address: Optional[int], parent):
        super().__init__(player, name, address, parent)

item_groups = {
    "Spots": [f"{color} Spot #{i}" for color in ["Red", "Blue", "Green", "Yellow"] for i in range(1, 7)],
    "Dots": [f"{limb} on {color}" for limb in ["Left Foot", "Right Foot", "Left Hand", "Right Hand"] for color in ["Red", "Blue", "Green", "Yellow"]],
}


class TwistepelagoWorld(World):
    game: str = "Twistepelago"
    options_dataclass = TwistepelagoOptions
    web = TwistepelagoWeb()
    ap_world_version = "0.0.3"
    item_name_groups = item_groups
    
    item_name_to_id = {
        "Red Spot #1": 61,
        "Red Spot #2": 62,
        "Red Spot #3": 63,
        "Red Spot #4": 64,
        "Red Spot #5": 65,
        "Red Spot #6": 66,
        "Blue Spot #1": 71,
        "Blue Spot #2": 72,
        "Blue Spot #3": 73,
        "Blue Spot #4": 74,
        "Blue Spot #5": 75,
        "Blue Spot #6": 76,
        "Green Spot #1": 81,
        "Green Spot #2": 82,
        "Green Spot #3": 83,
        "Green Spot #4": 84,
        "Green Spot #5": 85,
        "Green Spot #6": 86,
        "Yellow Spot #1": 91,
        "Yellow Spot #2": 92,
        "Yellow Spot #3": 93,
        "Yellow Spot #4": 94,
        "Yellow Spot #5": 95,
        "Yellow Spot #6": 96,
        "Left Foot on Red": 101,
        "Left Foot on Blue": 102,
        "Left Foot on Green": 103,
        "Left Foot on Yellow": 104,
        "Right Foot on Red": 111,
        "Right Foot on Blue": 112,
        "Right Foot on Green": 113,
        "Right Foot on Yellow": 114,
        "Left Hand on Red": 121,
        "Left Hand on Blue": 122,
        "Left Hand on Green": 123,
        "Left Hand on Yellow": 124,
        "Right Hand on Red": 131,
        "Right Hand on Blue": 132,
        "Right Hand on Green": 133,
        "Right Hand on Yellow": 134,
        "Both Hands on Red": 141,
        "Both Feet on Blue": 151,
        "Left Hand and Foot on Yellow": 161,
        "Right Hand and Foot on Green": 171,
        "Timer Speedup": 200,
        "Star": 201,
        "Filler": 300,
        "Victory": 301,
    }
    
    fillers = {
        "Nose": 401,
        "Jail": 402,
        "Leg cramp": 403,
        "Spinner noise": 404,
        "A knight": 405,
        "Grass": 406,
        "Uno reverse": 407,
        "Get out of jail free card": 408,
        "Catan wood": 409,
        "Twisted ankle": 410,
        "Crisp high five": 411,
        "Ludo piece": 412,
        "10 jumping jacks": 413,
        "Handstand and squat": 414,
        "Loose button": 415,
        "Left tentacle on orange": 416,
        "Cookie": 417,
        "Water break": 418,
        "Sip of water": 419,
        "Some random things from Chris' room": 420,
    }
    
    item_name_to_id = item_name_to_id | fillers
    
    location_name_to_id = {f"{i} score": 67 + i for i in range(1,101)}
    
    def create_item(self, name: str) -> Item:
        return Item(name, ItemClassification.filler if name == "Filler" else ItemClassification.progression, 
                    self.item_name_to_id[name], self.player)
    
    def get_filler_item_name(self) -> str:
        return self.random.choice(list(self.fillers))
        
    def create_items(self):
        
        # make a list spots which has all keys of item_name_to_id with id between 60 and 99:
        spots = []
        dots = []
        for item_name, item_id in self.item_name_to_id.items():
            if 60 <= item_id < 100:
                spots.append(item_name)
            if 100 <= item_id < 200:
                dots.append(item_name)
                
        # pick 4 random spots and put them in start inventory
        for color in ["Red", "Blue", "Green", "Yellow"]:
            # pick a random dot and a random spot with that color in it, remove it from dots/spots and add to precol
            dot = self.random.choice([d for d in dots if color in d])
            dots.remove(dot)
            spot = self.random.choice([s for s in spots if color in s])
            spots.remove(spot)
            self.multiworld.push_precollected(self.create_item(dot))
            self.multiworld.push_precollected(self.create_item(spot))
            
        items_to_add = spots + dots
        items_to_add += ["Timer Speedup"] * 8
        items_to_add += ["Star"] * 4
        items_to_add += [self.get_filler_item_name()] * 51
       
        for item in items_to_add:
            self.multiworld.itempool.append(self.create_item(item))

    def create_regions(self):
        #locations - equal to the number of steps
        self.menu = Region("Menu", self.player, self.multiworld)

        for i in range(1, 101):
            loc = TwistepelagoLocation(self.player, f"{i} score", address=67+i, parent=self.menu)
            self.menu.locations.append(loc)

        self.multiworld.regions.append(self.menu)
        
        score_for_goal = self.options.score_for_goal.value
        
        self.get_location(f"{score_for_goal} score").place_locked_item(self.create_item("Victory"))
        self.get_location(f"{score_for_goal} score").address = None
        
    def calculate_possible(self, state):
        items = []
        for name, counter in state.prog_items[self.player].items():
            items += [name] * counter
        spots = [i for i in items if "Spot" in i]
        dots = [i for i in items if " on " in i]
        
        possible = 0
        for i in dots:
            color = i.split(" on ")[1]
            for s in spots:
                if color in s:
                    spots.remove(s)
                    possible += 1
                    break
        
        return possible * (1 + 0.25 * state.count("Timer Speedup", self.player) + 0.5 * state.count("Star", self.player))
    
    def set_rules(self):
        #rules - each step requires having that many clues
        for i, loc in enumerate(self.menu.locations):
            set_rule(loc, 
                lambda state, step=i+1: 
                    self.calculate_possible(state) 
                    >= step
            )
        
        #victory - have number of clues equal to number of steps
        self.multiworld.completion_condition[self.player] = lambda state: state.has("Victory", self.player)

    def fill_slot_data(self):
        slot_data = {}
        slot_data["apworld_version"] = self.ap_world_version
        slot_data["score_for_goal"] = self.options.score_for_goal.value
        return slot_data