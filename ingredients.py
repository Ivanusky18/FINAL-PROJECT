class Ingredient:
    """ This class contains all the ingredients used in the preparations """
    def __init__(self, name: str, sprites: dict, dimensions: dict):
        """ Init method of the class
        :param name: the name of the ingredient
        :param sprites: the sprites for the ingredients
        :dimensions: the sizes of the sprites used for this class
        """

        # Setting the attributes
        self.name = name
        self.__sprites = sprites
        self.__dimensions = dimensions

        # Initially the ingredients will not be chopped
        self.__status = "raw"

    # Properties
    @property
    def name(self) -> str:
        return self.__name

    @property
    def status(self) -> str:
        """ The state is read only: it can only change using the chop method """
        return self.__status

    # We make image a read only attribute, so we eliminate the setter
    @property
    def image(self) -> tuple:
        """ Read only attribute: the image depends on the status of the ingredient """
        sprite = self.__sprites[self.__status]
        result = (0, sprite[0], sprite[1], self.__dimensions["sprite_width"], self.__dimensions["sprite_height"])
        return result

    # Setters
    @name.setter
    def name(self, value: str):
        if not isinstance(value, str):
            raise TypeError("The ingredient name must be a string")
        else:
            self.__name = value.lower()

    # Methods
    def chop(self):
        """ Chops the ingredient if it is raw (only the egg can not be chopped, which stays the same """
        if self.__status == "raw" and "chopped" in self.__sprites:
            self.__status = "chopped"

    def image_in_grid(self, position: int) -> tuple:
        """ Returns the image of the ingredient placed in a 2 x 2 grid inside a tile, so that several
        ingredients fit on a dish or on a chopping board
        :param position: the position of the ingredient in its list (0 top left, 1 top right, 2 bottom left, 3 bottom right)
        :return: the tuple (dx, dy, image), where dx and dy are the position inside the tile
        """
        # The grid has 4 places: from the fifth ingredient on, it starts again from the top left
        position = position % 4
        # Column (0 or 1) and row (0 or 1) of the grid, multiplied by the size of the icon
        x = (position % 2) * self.__dimensions["sprite_width"]
        y = (position // 2) * self.__dimensions["sprite_height"]
        return (x, y, self.image)