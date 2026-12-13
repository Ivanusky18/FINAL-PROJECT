# Importing the stations class (one of t he difficulties we found during the developing)
from stations import Station

class Kitchen:
    """ This class contains the space where the chefs move and work """
    def __init__(self, textures: dict, sprites: dict, dimensions: dict, walkable_textures: list, stations: list, station_config: dict):
        """ Method that creates the kitchen.
        :param textures: all the different blocks that compose the layout
        :param sprites: the sprites for each of those textures
        :param dimensions: the sizes of the sprites used for this class
        :param walkable_textures: contains all the textures in which the chefs can move (just the floor)
        :param stations: those textures cataloged as stations, that can be used to perform different mechanics
        :param station_config: only 
        """

        # Setting the attributes
        self.__textures = textures
        self.__sprites = sprites
        self.__dimensions = dimensions
        self.__walkable_textures = walkable_textures
        self.__stations = {}
        for key in self.__textures:
            row = int(key)
            for column in range(len(self.__textures[key])):
                texture = self.__textures[key][column]
                # Only the textures in the list of stations become Station objects
                if texture in stations:
                    self.__stations[(row, column)] = Station(texture, station_config)

    # Properties
    @property
    def textures(self) -> dict:
        """Returns the kitchen layout."""
        return self.__textures

    @property
    def scan(self):
        """ This method is used to draw each texture where it belongs """
        scanner = []
        for key in self.__textures:
            row = int(key) 
            for column in range(len(self.__textures[key])): # This loop covers for each list inside "textures", each element
                text = self.__textures[key][column]
                x = column * self.__dimensions["sprite_width"] # This takes the x coordinate of the sprite in the layout
                y = 32 + row * self.__dimensions["sprite_width"] # This takes de y coordinate of the sprite in the layout In each turn it takes a tuple of three elements: text, x and y
                sprite = self.__sprites[text]
                scanner.append((text, x, y))
        return scanner
    
    @property
    def contents(self) -> list:
        """ Read only: what is on the stations, as a list of tuples (x, y, image) to draw them """
        result = []
        for tile in self.__stations:
            x = tile[1] * self.__dimensions["sprite_width"]
            y = 32 + tile[0] * self.__dimensions["sprite_height"]
            for element in self.__stations[tile].images:
                result.append((x + element[0], y + element[1], element[2]))
        return result
    # Methods
    def image(self, texture: str) -> tuple:
        """ Returns the image of a texture as pyxel needs it:
        (image_bank, starting_x, starting_y, horizontal_size, vertical_size)
        :param texture: the name of the texture, for example "F" or "CUT"
        """
        sprite = self.__sprites[texture]
        return (0, sprite[0], sprite[1], self.__dimensions["sprite_width"],
                self.__dimensions["sprite_height"])
             
    def collition(self, x: int, y: int) -> bool:
        """ Returns True if a chef placed at (chef_x, chef_y) would touch a texture that is not walkable """
        height = self.__dimensions["sprite_height"]
        width = self.__dimensions["sprite_width"]
        collition = False
        for element in self.scan: # This loop covers for each list inside "textures", each element
            # The chef (16x16) touches this texture (16x16) if both squares overlap
            touches = x < element[1] + width and element[1] < x + width and y < element[2] + height and element[2] < y + height
            if touches and element[0] not in self.__walkable_textures:
                collition = True
        return collition

    # Methods for station
    def act(self, chef):
        """ The chef uses the station of the tile they are facing
        :param chef: the chef that pressed the action key
        """
        result = None
        tile = chef.facing_tile
        if tile in self.__stations:
            result = self.__stations[tile].interact(chef)   
        return result
    def new_level_reset(self):
                '''Clears the kitchen'''
                for tile in self.__stations:
                    self.__stations[tile].new_level_reset()