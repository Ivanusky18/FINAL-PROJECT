# Importing the pyxel library
import pyxel
# Importing the Chef class
from chef import Chef
# Importing the Kitchen class
from kitchen import Kitchen
# Importing the json library to be able to read the configuration file
import json

class Board:
    """ This class contains a simple board """
    def __init__(self, file_name: str):     
        """ Method that creates the board.
        :param width: the width of the board
        :param height: the height of the board
        :param chef: the object of the first chef, the one in the upper part of the kitchen
        :param chef2: the object of the second chef, the one in the lower part of the kitchen
        :param kitchen: the object of the kitchen occupied by the chefs
        :param timer: for counting the number of seconds
        """

        # Opening the file so that the board can access the whole json file
        with open(file_name, "r") as file:
            # Now data is a dictionary with all the required configuration
            data = json.load(file)

        # Setting the width and height attributes for the board, obtained from the json file
        # These are the only non-private attributes in the Board class, so boyh have a property and a setter
        self.width = data.get("board_width")
        self.height = data.get("board_height")

        # The board will contain a Chef in the middle of it, so one of the attributes of the board will be a Chef object. 
        # Note that what is at the middle of the board is the top left corner of the chef.
        self.__chef = Chef(self.width // 2, 64, "upper", data.get("Chefs"), data.get("sprites_dimensions"), data.get("service_board_height"))
        self.__chef2 = Chef(self.width // 2, 128, "lower", data.get("Chefs"), data.get("sprites_dimensions"), data.get("service_board_height"))
    
        # Creating the attributes for the kitchen
        station_config = {"dish_sprites": data.get("dish_sprites"),
                          "sprites_dimensions": data.get("sprites_dimensions"),
                          "ingredient_box": data.get("ingredient_box"),
                          "ingredients": data.get("ingredients"),
                          "recipes": data.get("recipes"),
                          "fails": data.get("fails"),
                          "icon_dimensions": data.get("icon_dimensions")}
        self.__kitchen = Kitchen(data.get("textures"), data.get("textures_sprites"), data.get("sprites_dimensions"), data.get("walkable_textures"), data.get("Stations"), station_config)

        # This attribute will count the seconds
        self.__timer = 0
        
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

        # To put the chef in the default position when not walking    
        self.__chef.walking = False
        self.__chef2.walking = False

        # By using elifs (personal choice) the chef can only move in one direction at the same time
        # To move the first chef
        if pyxel.btn(pyxel.KEY_A):
            self.__chef.move("left", self.width, self.height, self.__kitchen.collition(self.__chef.x - 1, self.__chef.y))
        elif pyxel.btn(pyxel.KEY_D):
            self.__chef.move("right", self.width, self.height, self.__kitchen.collition(self.__chef.x + 1, self.__chef.y))
        elif pyxel.btn(pyxel.KEY_W):
            self.__chef.move("up", self.width, self.height, self.__kitchen.collition(self.__chef.x, self.__chef.y - 1))
        elif pyxel.btn(pyxel.KEY_S):
            self.__chef.move("down", self.width, self.height, self.__kitchen.collition(self.__chef.x, self.__chef.y + 1))
        # To move the second chef
        if pyxel.btn(pyxel.KEY_LEFT):
            self.__chef2.move("left", self.width, self.height, self.__kitchen.collition(self.__chef2.x - 1, self.__chef2.y))
        elif pyxel.btn(pyxel.KEY_RIGHT):
            self.__chef2.move("right", self.width, self.height, self.__kitchen.collition(self.__chef2.x + 1, self.__chef2.y))
        elif pyxel.btn(pyxel.KEY_UP):
            self.__chef2.move("up", self.width, self.height, self.__kitchen.collition(self.__chef2.x, self.__chef2.y - 1))
        elif pyxel.btn(pyxel.KEY_DOWN):
            self.__chef2.move("down", self.width, self.height, self.__kitchen.collition(self.__chef2.x, self.__chef2.y + 1))

        # To
        if not self.__chef.walking:
            self.__chef.walk_counter = 0
            self.__chef.walk_frame = False
        if not self.__chef2.walking:
            self.__chef2.walk_counter = 0
            self.__chef2.walk_frame = False

        # For holding or acting the player has to press once at a time, so we use btnp
        if pyxel.btnp(pyxel.KEY_LSHIFT):
            self.__kitchen.act(self.__chef)
        if pyxel.btnp(pyxel.KEY_RSHIFT):
            self.__kitchen.act(self.__chef2)

        # We increase the timer every 30 fps
        if pyxel.frame_count % 30 == 0:
            self.__timer +=1

    def draw(self):
        """
        This is the pyxel method that gets executed in every iteration of the game (every frame). 
        It includes all the code to draw the sprites of the game.
        """
        # Erasing the previous screen
        pyxel.cls(0)

        # Drawing the textures (floor, walls, worktop, stations...)
        for element in self.__kitchen.scan:
            pyxel.blt(element[1], element[2], *self.__kitchen.image(element[0]))

        # Drawing the dishes left on the stations
        for element in self.__kitchen.contents:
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

        # Drawing the timer
        pyxel.text(self.width - 30, 10, "Time:" + str(self.__timer), 7)