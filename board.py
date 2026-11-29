# Importing the pyxel library
import pyxel
# Importing the Chef class
from chef import Chef
# Importing the Ingredient class
from ingredients import Ingredient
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
        :param ingredients:
        :param walkable_textures:
        :param textures:
        :param timer: for counting the number of seconds
        """

        # Opening the file so that the board can access the whole json file
        with open(file_name, "r") as file:
            # Now data is a dictionary with all the required configuration
            data = json.load(file)

        # Setting the attributes for the board, obtained from the json file
        self.width = data.get("board_width")
        self.height = data.get("board_height")

        # The board will contain a Chef in the middle of it, so one of the attributes of the board will be a Chef object. 
        # Note that what is at the middle of the board is the top left corner of the chef.
        self.__chef = Chef(self.width // 2, 64, "upper", data.get("Chefs"), data.get("sprites_dimensions"))
        self.__chef2 = Chef(self.width // 2, 128, "lower", data.get("Chefs"), data.get("sprites_dimensions"))

        # Creating the attributes for the ingredients
        ingredients = data.get("ingredients")
        self.__ingredients = []
        for name in ingredients:
            ingr = Ingredient(name, ingredients[name], data.get("sprites_dimensions"))
            self.__ingredients.append(ingr)
    
        # Creating the attributes for the kitchen
        self.__kitchen = Kitchen(data.get("textures"), data.get("textures_sprites"), data.get("sprites_dimensions"), data.get("walkable_textures"))

        # Creating the dish object
        # self.__dish = Dish(data.get("ingredients"), data.get("recipes"), data.get("dish_sprites"), data.get("sprites_dimensions"))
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
        """ This is the pyxel method that gets executed in every iteration of
        the game (every frame). You need to put here all the code that has to
        be executed in every frame. Now it contains the logic to exit the
        program if Q key is pressed and to move the chef horizontally / vertically 
        if an arrow key is pressed.
        """

        # To exit the game
        if pyxel.btn(pyxel.KEY_Q):
            pyxel.quit()

        # To put the chef in the standard position when not walking    
        self.__chef.walking = False
        self.__chef2.walking = False

        # To move the first chef. If chef can only move in one direction at the same time: elif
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

        if not self.__chef.walking:
            self.__chef.walk_counter = 0
            self.__chef.walk_frame = False

        if not self.__chef2.walking:
            self.__chef2.walk_counter = 0
            self.__chef2.walk_frame = False

        # Action key for the first chef
        if pyxel.btn(pyxel.KEY_LSHIFT):
            self.__chef.acting = True
        else:
            self.__chef.acting = False

        # Action key for the second chef:
        if pyxel.btn(pyxel.KEY_RSHIFT):
            self.__chef2.acting = True
        else:
            self.__chef2.acting = False

        # We increase the timer every 30 fps
        if pyxel.frame_count % 30 == 0:
            self.__timer +=1

    def draw(self):
        """
        This is the pyxel method that gets executed in every iteration of
        the game (every frame). You need to put here all the code to draw the
        sprites of the game.
        """
        # Erasing the previous screen
        pyxel.cls(0)

        # We draw the textures
        for element in self.__kitchen.scan:
            pyxel.blt(element[1], element[2], *self.__kitchen.image(element[0]))
        
        # Drawing the chefs. Parameters of pyxel.blt are (x, y, sprite_tuple)
        # The * is used to unpack the sprite tuple
        pyxel.blt(self.__chef.x, self.__chef.y, *self.__chef.image, 0)
        pyxel.blt(self.__chef2.x, self.__chef2.y, *self.__chef2.image, 0)

        # A text to show the position of the chef, parameters of pyxel.text are (x, y, text, color)
        # pyxel.text(10, 10, f"({self.__chef.x}, {self.__chef.y})", 7)
        # For the second chef:
        # pyxel.text(10, 20, f"({self.__chef2.x}, {self.__chef2.y})", 7)

        # Showing action above the first chef:
        if self.__chef.acting:
            pyxel.text(self.__chef.x - 3, self.__chef.y - 8, "Action", 7)

        # Showing action above the second chef:
        if self.__chef2.acting:
            pyxel.text(self.__chef2.x - 3, self.__chef2.y - 8, "Action", 7)

        # We draw the timer
        pyxel.text(self.width - 30, 10, "Time:" + str(self.__timer), 7)