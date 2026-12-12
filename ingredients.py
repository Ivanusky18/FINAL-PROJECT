class Ingredient:
    """ This class contains all the ingredients used in the preparations """
    def __init__(self, name: str, sprites: dict, dimensions: dict):
        """ Init method of the class
        :param name: the name of the ingredient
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
    def cut(self, status: str):
        """ This method cuts the ingredients 
        :param status: indicates whether the ingredient is or not cut
        """
        STATUS = ("cut", "not cut")
        if not isinstance(status, str):
            raise TypeError("The status must be a string")
        elif status.lower() not in STATUS:
            raise ValueError("The status must be in status")
        
        if status == "cut" or self.chopping == True: # and cut_table_position == True:
            self.chopping = True

    def chop(self):
        """ Chops the ingredient if it is raw (only the egg can not be chopped, which stays the same """
        if self.__status == "raw" and "chopped" in self.__sprites:
            self.__status = "chopped"
#a