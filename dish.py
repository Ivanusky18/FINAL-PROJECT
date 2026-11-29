# class Dish:
    # def __init__(self, ingredients: list, recipe: str, sprites: dict, dimensions: dict):
        """ Method that created the class.
        :param: recipe """

        # self.__ingredients = ingredients
        # self.__recipe = recipe

        # Properties
        @property
        # def preparation(self) -> str:
            # return self.__preparation

        # Setters

        # Methods
        # def clear(self):
            """ Empties the dish (when it is thrown in the bin or its ingredients go into
            the blender or the pan) """
            self.__ingredients = []
            self.__preparation = ""