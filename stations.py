# Importing the Dish class
from dish import Dish
# Importing the Ingredient class
from ingredients import Ingredient

class Station:
    """ This class contains all the elements of the kitchen the chefs can interact with """
    def __init__(self, kind: str, config: dict):
        """ Init method of the class
        :param kind: the type of station. This is, the name of its texture in the layout (comes from the kitchen class)
        :param config: the data of the json file that the stations need
        """

        # The kind never changes, so it has no setter and we check it here
        if not isinstance(kind, str):
            raise TypeError("The kind of the station must be a string")
        
        # Setting the kind and the configuration
        self.__kind = kind
        self.__config = config

        # Initially, there will be not dish left on the station
        self.__dish = None

        # Initially the chopping board will have no ingredients
        self.__ingredients = []

        # Initially, the pan and the blender will have nothing inside
        self.__preparation = ""

    # Properties
    @property
    def kind(self) -> str:
        """ Read only: the type of the station """
        return self.__kind

    @property
    def has_station_dish(self) -> bool:
        """ Read only: True if there is a dish on the station """
        return self.__dish is not None

    @property
    def images(self) -> list:
        """ Read only: what is on the station, as a list of tuples (dx, dy, image), where dx and dy
        are the position inside the tile. Empty list if there is nothing on the station """
        result = []
        if self.has_station_dish:
            # Worktop or hand-over surface with a dish: the dish and its ingredients
            result = self.__dish.images
        elif self.__preparation != "":
            # Blender or pan with a preparation: we draw the sprite of that finished dish
            sprite = self.__config["dish_sprites"][self.__preparation]
            dimensions = self.__config["sprites_dimensions"]
            result.append((0, 0, (0, sprite[0], sprite[1], dimensions["sprite_width"], dimensions["sprite_height"])))
        else:
            # Chopping board: its ingredients in the grid (if there are none, the list stays empty)
            for position in range(len(self.__ingredients)):
                result.append(self.__ingredients[position].image_in_grid(position))
        return result

    # Methods
    def interact(self, chef) -> str:
        """ Method that contains the action of the station which the chef is facing when pressing the action key.
        What happens depends on the kind of station
        :param chef: the chef that presses the action key
        """
        result = ""
        if self.__kind == "PLATES":
            self.__use_plates(chef)
        elif self.__kind == "BIN":
            # If the chef doesn't have a dish, nothing happens and the program keeps working
            if chef.has_dish:
                # It empties the dish, but the chef keeps it
                chef.dish.clear() 
        elif self.__kind == "WT" or self.__kind == "CONNECTION":
            self.__use_wt_connection(chef)
        elif self.__kind == "DELIVERY":
            result = self.__delivery(chef)
        elif self.__kind in self.__config["ingredient_box"]:
            self.__use_ingredient_box(chef)
        elif self.__kind == "CUT":
            self.__use_chopping_board(chef)
        elif self.__kind in self.__config["fails"]:
            self.__use_blender_pan(chef)
        return result

    # A private method for each station functionality
    def __use_plates(self, chef):
        """ A chef takes a new empty dish from the stack of plates (only if not holding anything).
        Only Chef 2 can reach it, because the stack is in the lower zone
        :param chef: the chef that presses the action key
        """
        if not chef.has_dish:
            chef.take_dish(Dish(self.__config["dish_sprites"], self.__config["sprites_dimensions"]))

    def __use_wt_connection(self, chef):
        """ Worktop or connection surface where the chef leaves their dish if the surface is free 
        or picks up the dish on it if not holding anything
        or makes the ingredients of the dish go into the dish on the surface
        :param chef: the chef that presses the action key
        """
        if chef.has_dish and not self.has_station_dish:
            self.__dish = chef.leave_dish()
        elif not chef.has_dish and self.has_station_dish:
            chef.take_dish(self.__dish)
            self.__dish = None
        elif chef.has_dish and self.has_station_dish:
            # Ingredients can be added to the dish only if it doesn't already have a prepared recipe
            if len(chef.dish.ingredients) > 0 and self.__dish.recipe == "":
                for ingredient in chef.dish.take_ingredient_to_station():
                    self.__dish.new_ingredient(ingredient)
            # A preparation goes into the other dish only if that dish is empty
            elif chef.dish.recipe != "" and self.__dish.is_empty:
                self.__dish.recipe = chef.dish.recipe
                chef.dish.clear()

    def __use_ingredient_box(self, chef):
        """ Adds a new raw ingredient of its box to the dish the chef carries. Nothing happens if the chef is empty-handed
        :param chef: the chef that presses the action key
        """
        if chef.has_dish:
            # The name of the ingredient, from the configuration file
            name = self.__config["ingredient_box"][self.__kind]
            chef.dish.new_ingredient(Ingredient(name, self.__config["ingredients"][name], self.__config["icon_dimensions"]))

    def __use_chopping_board(self, chef):
        """ A chef with ingredients in the dish leaves them on the chopping board, where there are chopped.
        A chef with an empty dish takes the ingredients from the chopping board.
        :param chef: the chef that presses the action key
        """
        if chef.has_dish:
            dish = chef.dish
            if len(dish.ingredients) > 0 and len(self.__ingredients) == 0:
                # The ingredients go from the dish to the board
                self.__ingredients = dish.take_ingredient_to_station()
                for ingredient in self.__ingredients:
                    ingredient.chop()
            elif dish.is_empty and len(self.__ingredients) > 0:
                # The ingredients go from the board to the dish
                for ingredient in self.__ingredients:
                    dish.new_ingredient(ingredient)
                self.__ingredients = []

    def __use_blender_pan(self, chef):
        """ A chef with ingredients in the dish puts them all in the empty blender / pan, where they become a preparation. 
        A chef with an empty dish takes out the preparation
        :param chef: the chef that pressed the action key
        """
        if chef.has_dish:
            dish = chef.dish
            if len(dish.ingredients) > 0 and self.__preparation == "":
                self.__preparation = self.__find_recipe(dish.take_ingredient_to_station())
            elif dish.is_empty and self.__preparation != "":
                dish.recipe = self.__preparation
                self.__preparation = ""
    
    def __find_recipe(self, ingredients: list) -> str:
        """ Checks which recipe of this piece of equipment the ingredients form
        :param ingredients: the list of Ingredient objects that go into the equipment
        :return: the name of the recipe, or the failed preparation of this equipment if they form none
        """
        # The ingredients as [name, status] pairs, the same format as the recipes in the configuration file
        ingredient_pairs = []
        for ingredient in ingredients:
            ingredient_pairs.append([ingredient.name, ingredient.status])

        # If no recipe matches, the equipment still does its job (blends or cooks)
        result = self.__config["fails"][self.__kind]
        recipes = self.__config["recipes"]
        for name in recipes:
            # The recipe must be made in this equipment and have exactly the same ingredients
            if recipes[name]["equipment"] == self.__kind and self.__same_ingredients(ingredient_pairs, recipes[name]["ingredients"]):
                result = name
        return result

    def __same_ingredients(self, pairs: list, expected: list) -> bool:
        """ Checks if two lists have the same ingredients, in any order.
        It works because no recipe has the same ingredient twice
        :param pairs: the [name, status] pairs of the ingredients that go into the equipment
        :param expected: the [name, status] pairs of the ingredients of a recipe
        :return: True if both lists have the same ingredients
        """
        # Nothing can be missing or extra, so both lists must have the same length
        same = len(pairs) == len(expected)
        # And each ingredient of the recipe must be among the ones that go in
        for item in expected:
            if item not in pairs:
                same = False
        return same

    def new_level_reset(self):
        """ Clears the content of the stations """
        self.__dish = None
        self.__ingredients = []
        self.__preparation = ""

    def __delivery(self, chef) -> str:
        """ Removes a dish from the chef and returns the recipe in it 
        :param chef: the chef that presses the action key
        """
        result = ""
        if chef.has_dish and not chef.dish.is_empty:
            result = chef.dish.recipe
            # Extra ingredients make the dish a wrong recipe
            if len(chef.dish.ingredients) > 0:
                result = "wrong_dish"
            chef.leave_dish()
        return result