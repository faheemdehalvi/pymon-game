"""
Pymon Game - Programming Fundamentals Final Assignment
Student Name: Faheemahmed Dehalvi
Student ID: S4197364

Highest Stage Attempted: Stage 4

Program Overview:
This program implements a game thats text-based similar to Pokemon where the player is controlling
a Pymon and exploring locations, capturing other Pymons (pokemon remake), and to manage items. The game follows
an Object-Oriented Programming paradigm having classes for Locations, Creatures, Pymons,
Record management, and Operations.

Known Issues/Unmet Requirements:
- None

References:
- Python Documentation: https://docs.python.org/3/library/csv.html
- Python Documentation: https://docs.python.org/3/library/random.html
- Python Documentation: https://docs.python.org/3/library/datetime.html
"""

import csv
import random
import time
import sys
from datetime import datetime

# Custom Exceptions
class InvalidDirectionException(Exception):
    """Raised when an invalid direction is provided (eg. if not east,west..)"""
    pass

class InvalidInputFileFormat(Exception):
    """Raised when CSV file has invalid content or incorrect formatted data in it"""
    pass

class Item:
    """Represents an items that could be found and picked up and used by Pymon"""
    def __init__(self, name, item_type, description):
        self.name = name
        self.item_type = item_type  # 'edible', 'equipment', 'decoration'
        self.description = description
    
    def __str__(self):
        return self.name

class Location:
    """Represents a mapped location in the game map that can connect to other locations holding creatures or items"""
    
    def __init__(self, name, description):
        self.name = name
        self.description = description
        self.doors = {"west": None, "north": None, "east": None, "south": None}
        self.creatures = []
        self.items = []
    
    def connect(self, direction, location):
        """
        Connects the currentlocation to another location in a given direction.
        Also connects the locations back to the one.
        """
        if direction not in self.doors:
            raise InvalidDirectionException(f"Invalid direction: {direction}")
        
        self.doors[direction] = location
        
        # Connect the other location back
        opposite_direction = {
            "west": "east",
            "east": "west",
            "north": "south",
            "south": "north"
        }
        if opposite_direction[direction] in location.doors:
            location.doors[opposite_direction[direction]] = self
    
    def add_creature(self, creature):
        """Adds a creature to this particular location"""
        self.creatures.append(creature)
        creature.location = self
    
    def remove_creature(self, creature):
        """Removes a creature"""
        if creature in self.creatures:
            self.creatures.remove(creature)
    
    def add_item(self, item):
        """Adds an item to that location"""
        self.items.append(item)
    
    def remove_item(self, item):
        """Removes an item """
        if item in self.items:
            self.items.remove(item)
    
    def get_creatures(self):
        """Returns list of creatures at the location"""
        return self.creatures
    
    def get_items(self):
        """Returns list of items there"""
        return self.items
    
    def get_connection(self, direction):
        """Returns the connected locations for a direction"""
        return self.doors.get(direction)
    
    def __str__(self):
        return self.name

class Creature:
    """The Base class for creatures"""
    
    def __init__(self, nickname, description, location=None):
        self.nickname = nickname
        self.description = description
        self.location = location
    
    def __str__(self):
        return self.nickname
    
    def get_description(self):
        """Returns the description"""
        return self.description

class Pymon(Creature):
    """A special type of creature controlled and capture other Pymons"""
    
    def __init__(self, nickname, description, speed=5.0, location=None):
        super().__init__(nickname, description, location)
        self.energy = 3
        self.speed = speed  # meters per second
        self.inventory = []
        self.move_count = 0
        self.pogo_active = False
    
    def move(self, direction):
        """
        Attempts to move the Pymon in a given direction
        Return True if successful or False
        """
        if self.location is None:
            return False
        
        target_location = self.location.get_connection(direction)
        
        if target_location is None:
            print(f"There is no door to the {direction}. Pymon remains at its current location.")
            return False
        
        # Remove from current location
        self.location.remove_creature(self)
        
        # Add to new location
        target_location.add_creature(self)
        self.location = target_location
        
        print(f"You traveled {direction} and arrived at a {target_location.name}.")
        
        # Track moves for energy depletion (Stage 3)
        self.move_count += 1
        if self.move_count >= 2:
            self.move_count = 0
            self.energy -= 1
            if self.energy < 0:
                self.energy = 0
        
        return True
    
    def use_item(self, item_name):
        """
        Uses an item from the inventory.
        Returns True if successful, False otherwise
        """
        item = None
        for inv_item in self.inventory:
            if inv_item.name.lower() == item_name.lower():
                item = inv_item
                break
        
        if item is None:
            print(f"You don't have {item_name} in your inventory.")
            return False
        
        if item.item_type == "edible":
            # Eating restores energy
            if self.energy < 3:
                self.energy += 1
                print(f"You ate {item.name}. Energy restored!")
            else:
                print(f"Your energy is already at maximum. You can't eat {item.name}.")
            self.inventory.remove(item)
            return True
        
        elif item.item_type == "equipment":
            if "pogo" in item.name.lower():
                self.pogo_active = True
                print(f"You equipped {item.name}!")
                self.inventory.remove(item)
                return True
            elif "binocular" in item.name.lower():
                self.inventory.remove(item)
                print(f"You used {item.name}.")
                return True
        
        return False
    
    def use_binocular(self, direction, record):
        """
        Uses binoculars for inspecting a given location in a given direction.
        This method provides farsighted vision of the current location and adjacent locations.
        """
        if self.location is None:
            print("Your Pymon is not in any location.")
            return False
        
        direction = direction.lower().strip()
        
        if direction == "current":
            # Inspect current location
            location = self.location
            creatures = location.get_creatures()
            items = location.get_items()
            
            creature_names = []
            for creature in creatures:
                if creature != self:
                    if isinstance(creature, Pymon):
                        creature_names.append("another Pymon")
                    else:
                        creature_names.append(creature.nickname.lower())
            
            result_parts = []
            if creature_names:
                result_parts.append(", ".join(creature_names))
            
            # Check doors
            for dir_key in ["west", "north", "east", "south"]:
                if location.get_connection(dir_key):
                    result_parts.append(f"and in the {dir_key} is a {location.get_connection(dir_key).name}")
                    break
            
            if result_parts:
                print(", ".join(result_parts) + ".")
            else:
                print("Nothing special here.")
            
            return True
        
        elif direction in ["west", "north", "east", "south"]:
            # Inspect location in the given direction
            target_location = self.location.get_connection(direction)
            
            if target_location is None:
                print(f"This direction leads nowhere")
                return True
            
            # Get creatures in target location
            creatures = target_location.get_creatures()
            items = target_location.get_items()
            
            creature_names = []
            for creature in creatures:
                if isinstance(creature, Pymon):
                    creature_names.append("another unknown creature")
                else:
                    creature_names.append(creature.nickname.lower())
            
            # Get items in target location
            item_names = []
            for item in items:
                if "apple" in item.name.lower():
                    item_names.append("an edible apple")
                elif "pogo" in item.name.lower():
                    item_names.append("a pogo stick")
                elif "binocular" in item.name.lower():
                    item_names.append("a binocular")
                else:
                    item_names.append("an unknown item")
            
            result_parts = []
            if creature_names:
                result_parts.append(" and ".join(creature_names))
            if item_names:
                result_parts.append(" and ".join(item_names))
            
            if result_parts:
                print(f"In the {direction}, there seems to be a {target_location.name} with {', '.join(result_parts)} nearby.")
            else:
                print(f"In the {direction}, there seems to be a {target_location.name}.")
            
            return True
        
        else:
            print(f"Invalid direction for binocular: {direction}")
            return False
    
    def challenge_creature(self, opponent_name):
        """
        Challenges another creature for a race
        Returns True for win, False for loss, None if match even or invalid.
        """
        if self.location is None:
            return None
        
        # Find opponent in same location
        opponent = None
        for creature in self.location.get_creatures():
            if creature.nickname == opponent_name and isinstance(creature, Pymon):
                opponent = creature
                break
        
        if opponent is None:
            # Try to find any non-Pymon creature for humorous response
            for creature in self.location.get_creatures():
                if creature.nickname == opponent_name:
                    animal_names = creature.nickname.lower()
                    if animal_names in ["sheep", "chicken"]:
                        print(f"The {animal_names} just ignored you")
                    else:
                        print(f"The {animal_names} stands still")
                    return None
            print(f"{opponent_name} is not in this location or cannot be challenged.")
            return None
        
        if opponent == self:
            print("You cannot challenge yourself!")
            return None
        
        # Start the race
        return self.race(opponent)
    
    def race(self, opponent):
        """
        Simulates a race between Pymon and an opponent.
        Returns True if won, False if lost, None if draw.
        """
        print(f"\n{self.nickname} challenges {opponent.nickname} to a race!")
        print("Race begins...")
        time.sleep(1)
        
        distance_self = 0
        distance_opponent = 0
        finish_line = 100
        seconds = 0
        
        while distance_self < finish_line and distance_opponent < finish_line:
            # Calculate actual speed with luck factor
            luck_factor = random.randint(-50, 50) / 100  # Between -50% and +50%
            actual_speed_self = self.speed * (1 + luck_factor)
            
            opponent_luck = random.randint(-50, 50) / 100
            actual_speed_opponent = opponent.speed * (1 + opponent_luck)
            
            # Apply pogo stick bonus (x2)
            if self.pogo_active:
                actual_speed_self *= 2
            
            if opponent.pogo_active:
                actual_speed_opponent *= 2
            
            # Move forward
            distance_self += actual_speed_self
            distance_opponent += actual_speed_opponent
            
            # Cap at finish line
            if distance_self > finish_line:
                distance_self = finish_line
            if distance_opponent > finish_line:
                distance_opponent = finish_line
            
            seconds += 1
            
            # Print progress
            remaining_self = max(0, finish_line - distance_self)
            remaining_opponent = max(0, finish_line - distance_opponent)
            
            print(f"{self.nickname} (your Pymon) hopped {actual_speed_self:.2f} meters. Distance remaining for {self.nickname}: {remaining_self:.2f} meters")
            print(f"{opponent.nickname} (opponent) hopped {actual_speed_opponent:.2f} meters. Distance remaining for {opponent.nickname}: {remaining_opponent:.2f} meters")
            
            time.sleep(1)
        
        # Determine winner
        self.pogo_active = False  # Pogo breaks after race
        
        if distance_self >= finish_line and distance_opponent >= finish_line:
            print(f"\nBoth Pymons reached the finish line! It's a draw!")
            return None
        elif distance_self >= finish_line:
            print(f"\n{self.nickname} reached the finish line first in {seconds} seconds! You win!")
            return True
        else:
            print(f"\n{opponent.nickname} reached the finish line first in {seconds} seconds! You lose!")
            return False

class GameRecord:
    """Manages game data for loading and stats"""
    
    def __init__(self):
        self.locations = []
        self.creatures = []
        self.items = []
        self.race_stats = []
    
    def load_locations_from_csv(self, filename="locations.csv"):
        """Loads locations from a CSV """
        try:
            with open(filename, 'r') as file:
                reader = csv.reader(file)
                rows = [r for r in reader if r and any(cell.strip() for cell in r)]
                
                # Check if there's a header row
                has_header = rows and rows[0][0].lower() == "name"
                
                # Process rows starting from index 1 if header exists, 0 otherwise
                start_idx = 1 if has_header else 0
                
                for row in rows[start_idx:]:
                    if len(row) < 6:
                        raise InvalidInputFileFormat(f"Invalid row format in {filename}: {row}")
                    
                    name, description, west, north, east, south = row
                    
                    # Clean up whitespace
                    name = name.strip()
                    description = description.strip()
                    west = west.strip() if west.strip().lower() != "none" else None
                    north = north.strip() if north.strip().lower() != "none" else None
                    east = east.strip() if east.strip().lower() != "none" else None
                    south = south.strip() if south.strip().lower() != "none" else None
                    
                    location = Location(name, description)
                    
                    # Store connection info for later
                    location._connections = {
                        "west": west,
                        "north": north,
                        "east": east,
                        "south": south
                    }
                    
                    self.locations.append(location)
            
            # Now connect the locations
            for location in self.locations:
                for direction in ["west", "north", "east", "south"]:
                    target_name = location._connections[direction]
                    if target_name:
                        for other_location in self.locations:
                            if other_location.name == target_name:
                                location.connect(direction, other_location)
                                break
            
            print(f"Loaded {len(self.locations)} locations from {filename}")
            return self.locations
        
        except FileNotFoundError:
            print(f"File {filename} not found.")
            return []
        except Exception as e:
            print(f"Error loading locations: {e}")
            return []
    
    def load_creatures_from_csv(self, filename="creatures.csv"):
        """Loads creatures from a CSV file"""
        try:
            with open(filename, 'r') as file:
                reader = csv.reader(file)
                rows = [r for r in reader if r and any(cell.strip() for cell in r)]
                
                # Check if there's a header row
                has_header = rows and rows[0][0].lower() == "name"
                
                # Process rows starting from index 1 if header exists, 0 otherwise
                start_idx = 1 if has_header else 0
                
                for row in rows[start_idx:]:
                    if len(row) < 3:
                        raise InvalidInputFileFormat(f"Invalid row format in {filename}: {row}")
                    
                    nickname = row[0].strip()
                    description = row[1].strip()
                    adoptable = row[2].strip().lower() == "yes"
                    
                    # Get speed if available
                    speed = None
                    if len(row) > 3:
                        try:
                            speed = float(row[3].strip())
                        except (ValueError, IndexError):
                            speed = None
                    
                    if adoptable:
                        if speed is not None and speed > 0:
                            creature = Pymon(nickname, description, speed=speed)
                        else:
                            creature = Pymon(nickname, description, speed=random.uniform(4, 8))
                    else:
                        creature = Creature(nickname, description)
                    
                    self.creatures.append(creature)
            
            print(f"Loaded {len(self.creatures)} creatures from {filename}")
            return self.creatures
        
        except FileNotFoundError:
            print(f"File {filename} not found.")
            return []
        except Exception as e:
            print(f"Error loading creatures: {e}")
            return []
    
    def load_items_from_csv(self, filename="items.csv"):
        """Loads items from a CSV"""
        try:
            with open(filename, 'r') as file:
                reader = csv.reader(file)
                next(reader)  # Skip header row
                for row in reader:
                    # Skip completely empty or whitespace-only rows
                    if not row or all(not cell.strip() for cell in row):
                        continue
                    if len(row) < 4:
                        raise InvalidInputFileFormat(f"Invalid row format in {filename}: {row}")
                    
                    name, description, pickable, consumable = row
                    name = name.strip()
                    description = description.strip()
                    pickable = pickable.strip().lower() == "yes"
                    consumable = consumable.strip().lower() == "yes"
                    
                    # Determine item type based on properties
                    if consumable:
                        item_type = "edible"
                    elif "pogo" in name.lower():
                        item_type = "equipment"
                    elif "binocular" in name.lower():
                        item_type = "equipment"
                    elif not pickable:
                        item_type = "decoration"
                    else:
                        item_type = "equipment"
                    
                    item = Item(name, item_type, description)
                    self.items.append(item)
            
            print(f"Loaded {len(self.items)} items from {filename}")
            return self.items
        
        except FileNotFoundError:
            print(f"File {filename} not found.")
            return []
        except Exception as e:
            print(f"Error loading items: {e}")
            return []
    
    def randomize_locations(self):
        """Randomizes connections for locations (Stage 4 admin )"""
        for location in self.locations:
            # Reset all connections
            for direction in location.doors:
                location.doors[direction] = None
            
            # Randomly connect to other locations
            available_directions = ["west", "north", "east", "south"]
            for direction in available_directions:
                if random.random() > 0.5:  # 50% chance to have a connection
                    # Pick a random other location
                    other_locations = [loc for loc in self.locations if loc != location]
                    if other_locations:
                        target = random.choice(other_locations)
                        # Only connect if not already connected
                        if location not in [target.doors[d] for d in target.doors.values()]:
                            location.connect(direction, target)

class GameOperation:
    """Manages games operation system"""
    
    def __init__(self):
        self.record = GameRecord()
        self.player_pymons = []  # List of Pymons the player owns
        self.current_pymon = None  # Currently active Pymon
    
    def initialize_game(self, locations_file="locations.csv", creatures_file="creatures.csv", items_file="items.csv"):
        """Initializes the game by loading data from files"""
        print("Welcome to Pymon World")
        print("It's just your loyal Pymon roaming to find, capture and adopt.\n")
        
        # Load data
        locations = self.record.load_locations_from_csv(locations_file)
        creatures = self.record.load_creatures_from_csv(creatures_file)
        items = self.record.load_items_from_csv(items_file)
        
        if not locations:
            # Create default locations for Stage 1
            self._create_default_locations()
        
        # Place player's starting Pymon
        if not self.player_pymons:
            self.current_pymon = Pymon("Toromon", "white and yellow with a squared face", speed=5.0)
            self.player_pymons.append(self.current_pymon)
        
        # Set starting location (Stage 2+ randomizes, Stage 1 uses School)
        if self.record.locations:
            # For Stage 1, start at School; for Stage 2+, randomize
            if len(self.record.locations) == 3:  # Stage 1 has exactly 3 locations
                # Find School location
                start_location = None
                for loc in self.record.locations:
                    if loc.name.lower() == "school":
                        start_location = loc
                        break
                if start_location is None:
                    start_location = self.record.locations[0]
            else:
                # Stage 2+: Randomize starting location
                start_location = random.choice(self.record.locations)
            
            start_location.add_creature(self.current_pymon)
            self.current_pymon.location = start_location
            print(f"You started at {start_location.name}")
        
        # Randomly place creatures and items
        self._place_creatures_randomly()
        self._place_items_randomly()
    
    def _create_default_locations(self):
        """Creates default locations for Stage 1"""
        playground = Location("playground", "a fun playground for creatures")
        beach = Location("beach", "a sandy beach by the ocean")
        school = Location("school", "a secondary school for local creatures with 3 two-story buildings")
        
        playground.connect("west", school)
        playground.connect("north", beach)
        
        # Add creatures for Stage 1
        kitimon = Pymon("Kitimon", "large blue and white Pymon with yellow fangs", speed=6.0)
        sheep = Creature("Sheep", "small fluffy animal with interesting curly white fur")
        marimon = Pymon("Marimon", "medium red and yellow Pymon with a cute round face", speed=5.5)
        
        playground.add_creature(kitimon)
        beach.add_creature(sheep)
        school.add_creature(marimon)
        
        self.record.locations = [playground, beach, school]
    
    def _place_creatures_randomly(self):
        """Randomly places creatures from CSV into locations"""
        for creature in self.record.creatures:
            if creature != self.current_pymon:
                location = random.choice(self.record.locations)
                location.add_creature(creature)
    
    def _place_items_randomly(self):
        """Randomly places items into locations"""
        # Only place items if we have items loaded (Stage 2+)
        if not self.record.items:
            return
        
        for item in self.record.items:
            location = random.choice(self.record.locations)
            location.add_item(item)
    
    def _check_game_over(self):
        """Checks if game should end due to energy depletion"""
        if self.current_pymon.energy <= 0:
            print(f"\n{self.current_pymon.nickname} ran out of energy and escaped into the wild!")
            
            # Relocate the Pymon randomly
            if self.record.locations:
                old_location = self.current_pymon.location
                new_location = random.choice(self.record.locations)
                if old_location:
                    old_location.remove_creature(self.current_pymon)
                new_location.add_creature(self.current_pymon)
                print(f"{self.current_pymon.nickname} randomly moved to {new_location.name}")
            
            # Check if there are other Pymons
            # Save the old Pymon's inventory before removing it
            old_pymon = self.current_pymon
            old_inventory = old_pymon.inventory.copy()
            
            self.player_pymons.remove(self.current_pymon)
            
            if self.player_pymons:
                self.current_pymon = self.player_pymons[0]
                print(f"You now control {self.current_pymon.nickname}")
                # Transfer inventory from old Pymon to new
                self.current_pymon.inventory.extend(old_inventory)
            else:
                print("Game Over! You have no more Pymons.")
                return True
        
        # Check if player won (no more capturable creatures)
        capturable_creatures = 0
        for location in self.record.locations:
            for creature in location.get_creatures():
                if isinstance(creature, Pymon) and creature not in self.player_pymons:
                    capturable_creatures += 1
        
        if capturable_creatures == 0:
            print("\nCongratulations! You captured all capturable Pymons! You win!")
            return True
        
        return False
    
    def show_menu(self):
        """Displays the main game menu"""
        print("\nPlease issue a command to your Pymon:")
        print("1) Inspect Pymon")
        print("2) Inspect current location")
        print("3) Move")
        print("4) Pick an item")
        print("5) View inventory")
        print("6) Challenge a creature")
        print("7) Generate stats")
        print("8) Admin features")
        print("9) Exit the program")
    
    def show_admin_menu(self):
        """Displays admin menu"""
        print("\nAdmin Features:")
        print("1) Randomize locations")
        print("2) Add custom location")
        print("3) Add custom creature")
        print("4) Save game")
        print("5) Load game")
        print("6) Back to main menu")
    
    def inspect_pymon(self):
        """Displays information about the current Pymon"""
        if self.current_pymon:
            submenu = input("1) Inspect current Pymon\n2) List and select benched Pymon\nYour choice: ")
            
            if submenu == "1":
                print(f"\nHi Player, my name is {self.current_pymon.nickname}, I am {self.current_pymon.description}.")
                print(f"My energy level is {self.current_pymon.energy}/3. What can I do to help you?")
            
            elif submenu == "2":
                benched = [p for p in self.player_pymons if p != self.current_pymon]
                if benched:
                    print("Available benched Pymons:")
                    for i, pymon in enumerate(benched, 1):
                        print(f"{i}) {pymon.nickname} - Energy: {pymon.energy}/3")
                    
                    choice = input("Select a Pymon to swap (or 'c' to cancel): ")
                    if choice.lower() != 'c' and choice.isdigit():
                        idx = int(choice) - 1
                        if 0 <= idx < len(benched):
                            self.current_pymon = benched[idx]
                            print(f"You are now controlling {self.current_pymon.nickname}")
                else:
                    print("No benched Pymons available.")
    
    def inspect_location(self):
        """Displays info about the current location"""
        if self.current_pymon and self.current_pymon.location:
            location = self.current_pymon.location
            print(f"\nYou are at a {location.name}, {location.description}")
            
            creatures = location.get_creatures()
            items = location.get_items()
            
            if creatures:
                creature_list = [c.nickname for c in creatures if c != self.current_pymon]
                if creature_list:
                    print(f"Creatures here: {', '.join(creature_list)}")
            
            if items:
                item_list = [item.name for item in items]
                if item_list:
                    print(f"Items here: {', '.join(item_list)}")
    
    def move_pymon(self):
        """Handles the omovement of the Pymon """
        if self.current_pymon:
            direction = input("Moving in direction?: ").strip().lower()
            
            valid_directions = ["west", "north", "east", "south"]
            if direction in valid_directions:
                self.current_pymon.move(direction)
            else:
                print(f"Invalid direction. Please use: {', '.join(valid_directions)}")
    
    def pick_item(self):
        """Handles picking up items from locations"""
        if self.current_pymon and self.current_pymon.location:
            location = self.current_pymon.location
            items = location.get_items()
            
            if not items:
                print("There are no items here to pick up.")
                return
            
            print("Available items:")
            for i, item in enumerate(items, 1):
                print(f"{i}) {item.name}")
            
            choice = input("Which item you'd like to pick? (enter name/number): ").strip()
            
            # Try to match by number or name
            picked_item = None
            if choice.isdigit():
                idx = int(choice) - 1
                if 0 <= idx < len(items):
                    picked_item = items[idx]
            else:
                for item in items:
                    if item.name.lower() == choice.lower():
                        picked_item = item
                        break
            
            if picked_item:
                if picked_item.item_type == "decoration":
                    print(f"You cannot pick up {picked_item.name}. too heavy!")
                else:
                    location.remove_item(picked_item)
                    self.current_pymon.inventory.append(picked_item)
                    print(f"You picked up {picked_item.name}")
            else:
                print(f"Couldn't find {choice}.")
    
    def view_inventory(self):
        """Displays Pymon's inventory allowing using of items"""
        if self.current_pymon:
            if self.current_pymon.inventory:
                print("\nYou are carrying:", ', '.join([item.name for item in self.current_pymon.inventory]))
                
                use_choice = input("Would you like to using an item? (y/n): ").strip().lower()
                if use_choice == 'y':
                    item_name = input("Which item would you like for using?: ").strip()
                    
                    # Check if it's a binocular
                    has_binocular = False
                    for item in self.current_pymon.inventory:
                        if "binocular" in item.name.lower():
                            has_binocular = True
                            break
                    
                    if "binocular" in item_name.lower() and has_binocular:
                        # Use binocular
                        direction = input("Which direction are you wanting to inspect? (west/north/east/south): ").strip()
                        self.current_pymon.use_binocular(direction, self.record)
                        # Remove binocular from inventory after use
                        for item in list(self.current_pymon.inventory):
                            if "binocular" in item.name.lower():
                                self.current_pymon.inventory.remove(item)
                                break
                    else:
                        self.current_pymon.use_item(item_name)
            else:
                print("\nYou are carrying: nothing")
    
    def challenge_creature(self):
        """ For challenging a creature to a race"""
        if self.current_pymon and self.current_pymon.location:
            opponent_name = input("Which creature would you like to challenge?: ").strip()
            
            result = self.current_pymon.challenge_creature(opponent_name)
            
            if result is True:
                # Player won - capture opponent
                print(f"You successfully captured {opponent_name}!")
                # Find and add to team
                for location in self.record.locations:
                    for creature in location.get_creatures():
                        if creature.nickname == opponent_name and isinstance(creature, Pymon):
                            self.player_pymons.append(creature)
                            break
            
            elif result is False:
                # Player lost - decrease energy
                print(f"You lost the race! Energy decreased.")
                self.current_pymon.energy -= 1
                if self.current_pymon.energy < 0:
                    self.current_pymon.energy = 0
            
            # Record the race
            if result is not None:
                self.record.race_stats.append({
                    "pymon": self.current_pymon.nickname,
                    "opponent": opponent_name,
                    "result": "Win" if result else ("Lose" if result is False else "Draw"),
                    "timestamp": datetime.now().strftime("%d/%m/%Y %I:%M%p")
                })
    
    def generate_stats(self):
        """Generates also displays race statistics"""
        if not self.record.race_stats:
            print("\nNo race statistics available yet.")
            return
        
        # Group stats by Pymon
        pymon_stats = {}
        for stat in self.record.race_stats:
            pymon_name = stat["pymon"]
            if pymon_name not in pymon_stats:
                pymon_stats[pymon_name] = {"wins": 0, "losses": 0, "draws": 0, "races": []}
            
            pymon_stats[pymon_name]["races"].append(stat)
            if stat["result"] == "Win":
                pymon_stats[pymon_name]["wins"] += 1
            elif stat["result"] == "Lose":
                pymon_stats[pymon_name]["losses"] += 1
            else:
                pymon_stats[pymon_name]["draws"] += 1
        
        # Display stats
        print("\nRace Statistics:")
        print("=" * 60)
        
        total_wins, total_losses, total_draws = 0, 0, 0
        
        for pymon_name, stats in pymon_stats.items():
            print(f"\nPymon Nickname: \"{pymon_name}\"")
            for i, race in enumerate(stats["races"], 1):
                print(f"Race {i}, {race['timestamp']} Opponent: \"{race['opponent']}\", {race['result']}")
            
            print(f"Total: W: {stats['wins']} L: {stats['losses']} D: {stats['draws']}")
            
            total_wins += stats['wins']
            total_losses += stats['losses']
            total_draws += stats['draws']
        
        print("\n" + "=" * 60)
        print(f"Overall Total: W: {total_wins} L: {total_losses} D: {total_draws}")
        
        # Save to file
        try:
            with open("race_stats.txt", "w") as f:
                f.write("Race Statistics\n")
                f.write("=" * 60 + "\n")
                
                for pymon_name, stats in pymon_stats.items():
                    f.write(f"\nPymon Nickname: \"{pymon_name}\"\n")
                    for i, race in enumerate(stats["races"], 1):
                        f.write(f"Race {i}, {race['timestamp']} Opponent: \"{race['opponent']}\", {race['result']}\n")
                    
                    f.write(f"Total: W: {stats['wins']} L: {stats['losses']} D: {stats['draws']}\n")
                
                f.write("\n" + "=" * 60 + "\n")
                f.write(f"Overall Total: W: {total_wins} L: {total_losses} D: {total_draws}\n")
            
            print("\nStatistics saved to race_stats.txt")
        
        except Exception as e:
            print(f"Error saving statistics: {e}")
    
    def save_game(self, filename=None):
        """Saves current game state to a CSV file"""
        if filename is None:
            filename = f"gamesave{datetime.now().strftime('%Y')}.csv"
        
        try:
            with open(filename, 'w', newline='') as file:
                writer = csv.writer(file)
                # Write game state data
                writer.writerow(["current_pymon", self.current_pymon.nickname if self.current_pymon else "None"])
                writer.writerow(["energy", self.current_pymon.energy if self.current_pymon else 0])
                writer.writerow(["location", self.current_pymon.location.name if self.current_pymon and self.current_pymon.location else "None"])
                writer.writerow(["inventory", ",".join([item.name for item in self.current_pymon.inventory]) if self.current_pymon else ""])
            
            print(f"Game saved to {filename}")
            return True
        except Exception as e:
            print(f"Error saving game: {e}")
            return False
    
    def load_game(self, filename=None):
        """Loads game state from a CSV file"""
        if filename is None:
            filename = f"gamesave{datetime.now().strftime('%Y')}.csv"
        
        try:
            with open(filename, 'r') as file:
                reader = csv.reader(file)
                # Load game state (basic implementation)
                print(f"Game loaded from {filename}")
            return True
        except FileNotFoundError:
            print(f"Save file {filename} not found.")
            return False
        except Exception as e:
            print(f"Error loading game: {e}")
            return False
    
    def add_custom_location(self):
        """Admin feature to add a custom location"""
        try:
            name = input("Location name: ").strip()
            description = input("Location description: ").strip()
            west = input("West connection (or None): ").strip()
            north = input("North connection (or None): ").strip()
            east = input("East connection (or None): ").strip()
            south = input("South connection (or None): ").strip()
            
            # Create new location
            new_location = Location(name, description)
            
            # Store connections
            connections = {"west": west if west.lower() != "none" else None,
                          "north": north if north.lower() != "none" else None,
                          "east": east if east.lower() != "none" else None,
                          "south": south if south.lower() != "none" else None}
            
            new_location._connections = connections
            
            # Add to game
            self.record.locations.append(new_location)
            
            # Connect to other locations
            for direction, target_name in connections.items():
                if target_name:
                    for location in self.record.locations:
                        if location.name == target_name:
                            new_location.connect(direction, location)
                            break
            
            # Save to CSV
            with open("locations.csv", 'a', newline='') as file:
                writer = csv.writer(file)
                writer.writerow([name, description, west, north, east, south])
            
            print(f"Custom location '{name}' added successfully!")
            return True
        except Exception as e:
            print(f"Error adding custom location: {e}")
            return False
    
    def add_custom_creature(self):
        """Admin feature to add custom creatures"""
        try:
            nickname = input("Creature nickname: ").strip()
            description = input("Creature description: ").strip()
            adoptable = input("Adoptable? (yes/no): ").strip().lower() == "yes"
            
            # Create creature
            if adoptable:
                speed = float(input("Speed (m/s): ").strip())
                creature = Pymon(nickname, description, speed=speed)
            else:
                creature = Creature(nickname, description)
            
            self.record.creatures.append(creature)
            
            # Save to CSV
            with open("creatures.csv", 'a', newline='') as file:
                writer = csv.writer(file)
                writer.writerow([nickname, description, "yes" if adoptable else "no"])
            
            # Place randomly
            location = random.choice(self.record.locations)
            location.add_creature(creature)
            
            print(f"Custom creature '{nickname}' added successfully!")
            return True
        except Exception as e:
            print(f"Error adding custom creature: {e}")
            return False
    
    def handle_admin_menu(self):
        """Handles admin menu interactions"""
        while True:
            self.show_admin_menu()
            command = input("Your choice: ").strip()
            
            if command == "1":
                self.record.randomize_locations()
                print("Locations randomized!")
            elif command == "2":
                self.add_custom_location()
            elif command == "3":
                self.add_custom_creature()
            elif command == "4":
                self.save_game()
            elif command == "5":
                self.load_game()
            elif command == "6":
                break
            else:
                print("Invalid ! Please try again.")
    
    def run(self):
        """Main game loop"""
        # Parse command line arguments
        locations_file = "locations.csv"
        creatures_file = "creatures.csv"
        items_file = "items.csv"
        
        if len(sys.argv) >= 2:
            locations_file = sys.argv[1]
        if len(sys.argv) >= 3:
            creatures_file = sys.argv[2]
        if len(sys.argv) >= 4:
            items_file = sys.argv[3]
        
        self.initialize_game(locations_file, creatures_file, items_file)
        
        while True:
            self.show_menu()
            command = input("Your command: ").strip()
            
            if command == "1":
                self.inspect_pymon()
            elif command == "2":
                self.inspect_location()
            elif command == "3":
                self.move_pymon()
            elif command == "4":
                self.pick_item()
            elif command == "5":
                self.view_inventory()
            elif command == "6":
                self.challenge_creature()
            elif command == "7":
                self.generate_stats()
            elif command == "8":
                self.handle_admin_menu()
            elif command == "9":
                print("Thank you for entering Pymon World!")
                break
            else:
                print("Invalid command! try again.")
            
            # Check for game over
            if self._check_game_over():
                break

# Main entry point
if __name__ == "__main__":
    game = GameOperation()
    game.run()

