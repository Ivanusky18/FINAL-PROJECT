class Dish:
    """ This class represents the dishes, which can be either empty, or hold ingredients or a prepared recipe"""
    def __init__(self, sprites: dict, dimensions: dict):
        """ Method that created the class.
        :param sprites: the sprites for the dishes (empty, gazpacho, ...)
        :param dimensions: the dimensions of the sprites
        """
        self.__sprites = sprites
        self.__dimensions = dimensions

        # The ingredients and recipe always start as empty lists/strings, because every dish is empty at a start:
        self.__ingredients = []
        self.__recipe = ""

    # Properties
    @property
    def ingredients(self) -> list:
        """ Read only: the ingredients only change with the methods of the class """
        return self.__ingredients

    @property
    def recipe(self) -> str:
        """Returns the name of the prepared recipe, or an empty string."""
        return self.__recipe

    @property
    def image(self) -> tuple:
        """ The image will be a read only attribute that returns the sprite of the dish with the corresponding recipe """
        if self.__recipe == "":
            sprite = self.__sprites["empty"]
        else:
            sprite = self.__sprites[self.__recipe]
        return (0, sprite[0], sprite[1], self.__dimensions["sprite_width"], self.__dimensions["sprite_height"])

    @property
    def is_empty(self) -> bool:
        """ Read only: True if the dish has no ingredients and no preparation """
        return len(self.__ingredients) == 0 and self.__recipe == ""

    @property
    def images(self) -> list:
        """ Read only: the dish and its ingredients, as a list of tuples (x, y, image).
        The dish goes first, so that the ingredients are drawn on top """
        result = [(0, 0, self.image)]
        for position in range(len(self.__ingredients)):
            result.append(self.__ingredients[position].image_in_grid(position))
        return result
        
    # Setters
    @recipe.setter
    def recipe(self, value: str):
        if not isinstance(value, str):
            raise TypeError("The recipe must be a string")
        elif value not in self.__sprites:
            raise ValueError("There is no sprite for that recipe")
        else:
            self.__recipe = value
        
    # Methods
    def clear(self):
        """ Empties the dish (when interacting with the bin, blender or pan) """
        self.__ingredients = []
        self.__recipe = ""

    def new_ingredient(self, ingredient):
        """ Adds an ingredient to the dish """
        self.__ingredients.append(ingredient)

    def take_ingredient_to_station(self) -> list:
        """ Takes all the ingredients out of the dish, which stays empty. The ingredients go to the dish on the worktop or connection
        """
        ingredients_to_station = self.__ingredients
        self.__ingredients = []
        return ingredients_to_station
# a