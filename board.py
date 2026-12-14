# Importing the pyxel library
import pyxel
# Importing the json library to be able to read the configuration file
import json
# Importing random numbers for the orders
import random
# Importing the Chef class
from chef import Chef
# Importing the Kitchen class
from kitchen import Kitchen
# Importing Order class
from order import Order

class Board:
    """ This class contains a simple board. It reads the configuration file and creates objects """
    def __init__(self, file_name: str):     
        """ Method that creates the board.
        :param file_name: path of the json configuration file
        """

        # Opening the file so that the board can access the whole json file
        with open(file_name, "r") as file:
            # Now data is a dictionary with all the required configuration
            data = json.load(file)

        # Setting the width and height attributes for the board, obtained from the json file
        # These are the only non-private attributes in the Board class, so both have a property and a setter
        self.width = data.get("board_width")
        self.height = data.get("board_height")

        # The board will contain two chefs in their starting positions.
        self.__chef_starting_positions = data.get("chef_start_positions")
        # Note that what is at the middle of the board is the top left corner of the chef.
        self.__chef = Chef(self.__chef_starting_positions["chef1"][0], self.__chef_starting_positions["chef1"][1], "upper", data.get("Chefs"), data.get("sprites_dimensions"), data.get("service_board_height"))
        self.__chef2 = Chef(self.__chef_starting_positions["chef2"][0], self.__chef_starting_positions["chef2"][1], "lower", data.get("Chefs"), data.get("sprites_dimensions"), data.get("service_board_height"))
    
        # Creating the attributes for the kitchen
        station_config = {"dish_sprites": data.get("dish_sprites"),
                          "sprites_dimensions": data.get("sprites_dimensions"),
                          "ingredient_box": data.get("ingredient_box"),
                          "ingredients": data.get("ingredients"),
                          "recipes": data.get("recipes"),
                          "fails": data.get("fails"),
                          "icon_dimensions": data.get("icon_dimensions")}
        self.__kitchen = Kitchen(data.get("textures"), data.get("textures_sprites"), data.get("sprites_dimensions"), data.get("walkable_textures"), data.get("service_board_height"), data.get("Stations"), station_config)

        self.__recipes = data.get("recipes")

        self.__dish_sprites = data.get("dish_sprites")
        self.__icon_dimensions = data.get("icon_dimensions")

        # Creating the list for the ongoing orders
        self.__current_orders = []

        # This attribute will set the timer
        self.__timer = data.get("service_duration")
        self.__level_duration = self.__timer

        # This attribute will set the seconds since the game started
        self.__time = 0

        # The first level --> 4 orders; each level adds 1 more
        self.__level = 1
        self.__orders_per_level = 3 + self.__level
        self.__orders_created = 0
        self.__order_interval = self.__timer // self.__orders_per_level
        self.__next_order_time = 3

        # This attribute will count the successful orders
        self.__score = 0
        # This attribute will count the number of failed orders
        self.__failures = 0

        # This attribute says if the game has finished
        self.__game_over = False
        
        # In this init we also need to initialize pyxel
        pyxel.init(self.width, self.height, title = "Service Rush", display_scale = 4)
        # Loading the pyxres file with the images
        pyxel.load("assets/resources.pyxres")
        # Running the game, this will call the update and draw methods in every frame, see API for more
        pyxel.run(self.update, self.draw)

    # Properties
    @property
    def width(self) -> int:
        return self.__width

    @property
    def height(self) -> int:
        return self.__height

    # Setters
    @width.setter
    def width(self, width: int):
        if not isinstance(width, int):
            raise TypeError("The width must be an integer")
        elif width < 1:
            raise ValueError("The width must be a positive integer")
        else:
            self.__width = width

    @height.setter
    def height(self, height: int):
        if not isinstance(height, int):
            raise TypeError("The height must be an integer")
        elif height < 1:
            raise ValueError("The height must be a positive integer")
        else:
            self.__height = height

    # Methods
    def update(self):
        """ This is the pyxel method that gets executed in every iteration of the game (every frame). Here is all the code that has to be executed in every frame.
        It contains the logic to exit the program if Q key is pressed, the walking animations and the movement of the chef horizontally / vertically if an arrow key is pressed.
        It also contains the acting logic when the action keys are pressed and the timer increase over time
        """
        # To exit the game
        if pyxel.btn(pyxel.KEY_Q):
            pyxel.quit()
        if self.__game_over: # Game over --> No necessity of update more
            return

        # By using elifs (personal choice) the chef can only move in one direction at the same time
        # To move the first chef
        if pyxel.btn(pyxel.KEY_A):
            self.__chef.move("left", self.width, self.height, self.__kitchen.collision(self.__chef.x - 1, self.__chef.y))
        elif pyxel.btn(pyxel.KEY_D):
            self.__chef.move("right", self.width, self.height, self.__kitchen.collision(self.__chef.x + 1, self.__chef.y))
        elif pyxel.btn(pyxel.KEY_W):
            self.__chef.move("up", self.width, self.height, self.__kitchen.collision(self.__chef.x, self.__chef.y - 1))
        elif pyxel.btn(pyxel.KEY_S):
            self.__chef.move("down", self.width, self.height, self.__kitchen.collision(self.__chef.x, self.__chef.y + 1))
        else:
            self.__chef.not_walking()
        # To move the second chef
        if pyxel.btn(pyxel.KEY_LEFT):
            self.__chef2.move("left", self.width, self.height, self.__kitchen.collision(self.__chef2.x - 1, self.__chef2.y))
        elif pyxel.btn(pyxel.KEY_RIGHT):
            self.__chef2.move("right", self.width, self.height, self.__kitchen.collision(self.__chef2.x + 1, self.__chef2.y))
        elif pyxel.btn(pyxel.KEY_UP):
            self.__chef2.move("up", self.width, self.height, self.__kitchen.collision(self.__chef2.x, self.__chef2.y - 1))
        elif pyxel.btn(pyxel.KEY_DOWN):
            self.__chef2.move("down", self.width, self.height, self.__kitchen.collision(self.__chef2.x, self.__chef2.y + 1))
        else:
            self.__chef2.not_walking()

        # For holding or acting the player has to press once at a time, so we use btnp
        if pyxel.btnp(pyxel.KEY_LSHIFT):
            delivered_recipe = self.__kitchen.act(self.__chef)
            if delivered_recipe != "":
                self.__serve_order(delivered_recipe)
        if pyxel.btnp(pyxel.KEY_RSHIFT): # Only the first chef deliver, so return is not necessary here
            self.__kitchen.act(self.__chef2)

        # If a failure caused game over --> Stop the update at this point
        if self.__game_over: 
            return
        
        # We decrease the timer every 30 fps
        if (self.__timer > 0 and # The timer stops at 0
            pyxel.frame_count > 0 and pyxel.frame_count % 30 == 0): # If not, the timer decreases on the first frame
            self.__timer -= 1
            
        if not self.__game_over and pyxel.frame_count > 0 and pyxel.frame_count % 30 == 0:
            self.__time += 1
            
            # Pending orders at the end of the service are not failures
            if self.__timer > 0:
                expired_orders = [] 
                
                # Decrease each order's time and collect the expired ones
                for order in self.__current_orders:
                    order.decrease_time()
                    if order.time_left == 0:
                        expired_orders.append(order)
                
                # Remove expired orders and apply their penalties
                for order in expired_orders:
                    if self.__failures < 3:
                        penalty = self.__recipes[order.customer_order]["penalty"]
                        self.__score -= penalty
                        if self.__score < 0:
                            self.__score = 0
                        self.__failure_number()
                    self.__current_orders.remove(order)

        # Add an order when it is time for one and there is room (3 orders max)
        if (self.__timer > 0 and self.__orders_created < self.__orders_per_level and self.__time >= self.__next_order_time
            and len(self.__current_orders) < 3 and not self.__game_over):
            self.__random_order()
            self.__orders_created += 1
            self.__next_order_time += self.__order_interval

        # When a level ends, everithing goes back to the original position
        if self.__timer == 0:
            self.__level += 1
            self.__timer = self.__level_duration
            self.__current_orders = []
            self.__kitchen.new_level_reset()
            self.__chef.reset(self.__chef_starting_positions["chef1"][0], self.__chef_starting_positions["chef1"][1])
            self.__chef2.reset(self.__chef_starting_positions["chef2"][0], self.__chef_starting_positions["chef2"][1])
            self.__orders_per_level = 3 + self.__level
            self.__orders_created = 0
            self.__order_interval = self.__level_duration // self.__orders_per_level
            self.__next_order_time = self.__time + 3

    def __random_order(self):
        """ A private method for choosing a random order """
        available_recipes = []
        for recipe in self.__recipes:
            available_recipes.append(recipe)

        random_n = random.randint(0, len(available_recipes) - 1)
        next_order = available_recipes[random_n]
        time_limit = self.__recipes[next_order]["time_limit"]

        order = Order(next_order, time_limit)
        self.__current_orders.append(order)

    def __serve_order(self, recipe_name: str):
        """ Matches a delivered recipe and updates the score or failures """
        matching_order = None
        for order in self.__current_orders:
            if matching_order == None and order.customer_order == recipe_name:
                matching_order = order
        if matching_order != None:
            points = self.__recipes[recipe_name]["points"]
            self.__score += points
            self.__current_orders.remove(matching_order)
        else:
            self.__failure_number()
    
    def __failure_number(self):
        """Adds a failure and ends the game after the third one."""
        if self.__failures < 3:
            self.__failures += 1
        if self.__failures == 3:
            self.__game_over = True

    def draw(self):
        """
        This is the pyxel method that gets executed in every iteration of the game (every frame). 
        It includes all the code to draw the sprites of the game.
        """
        # Erasing the previous screen
        pyxel.cls(0)
        
        if self.__game_over:
            pyxel.text ((self.width // 2) - 18, self.height // 2, "GAME OVER", 8)
            pyxel.text((self.width // 2) - 20, (self.height // 2) + 10, "Score: " + str(self.__score), 7)
            pyxel.text ((self.width // 2) - 52, (self.height // 2) + 20, "Game duration: " + str(self.__time) + " seconds", 6) 
            
        else:
            # Drawing the textures (floor, walls, worktop, stations...)
            for element in self.__kitchen.scan:
                pyxel.blt(element[1], element[2], *self.__kitchen.image(element[0]))

            # Drawing the dishes left on the stations
            for element in self.__kitchen.station_images:
                pyxel.blt(element[0], element[1], *element[2], 0)
            
            # Drawing the chefs (parameters of pyxel.blt are (x, y, sprite_tuple). The * is used to unpack the sprite tuple)
            pyxel.blt(self.__chef.x, self.__chef.y, *self.__chef.image, 0)
            pyxel.blt(self.__chef2.x, self.__chef2.y, *self.__chef2.image, 0)

            # If the chef carries a dish, it is drawn above the chef
            if self.__chef.has_dish:
                for element in self.__chef.dish.images:
                    pyxel.blt(self.__chef.x + element[0], self.__chef.y - 10 + element[1], *element[2], 0)
            if self.__chef2.has_dish:
                for element in self.__chef2.dish.images:
                    pyxel.blt(self.__chef2.x + element[0], self.__chef2.y - 10 + element[1], *element[2], 0)

            # Drawing the timer, the score and the number of failures
            pyxel.text(2, 2, "Time: " + str(self.__timer), 7) # Top-left corner
            pyxel.text(self.width - 55, 2, "Score: " + str(self.__score), 7) # Top-right corner
            pyxel.text(self.width - 55, 12, "Fails: " + str(self.__failures), 7)

            # Drawing the ongoing orders and their remaining time
            for pos in range(len(self.__current_orders)):
                order = self.__current_orders[pos] 
                if order.time_left <= 5:
                    time_colour = 8
                else:
                    time_colour = 7
                y = 10 + pos * 7 # To prevent the orders from overlapping   
                pyxel.text(2, y, order.customer_order + ": " + str(order.time_left), time_colour)
                sprite = self.__dish_sprites[order.customer_order]
                icon_y_pos = 8 + pos*8 # pos*8 separates the icons by 8 pyxels, the initial 8 moves them from the top edge of the services board
                pyxel.blt(self.width - 80, icon_y_pos, 0, sprite[0], sprite[1], self.__icon_dimensions["sprite_width"], self.__icon_dimensions["sprite_height"], 0) 