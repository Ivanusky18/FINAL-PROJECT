class Kitchen:
    def __init__(self, textures: dict, sprites: dict, dimensions: dict, walkable_textures = dict):
        # Setting the attributes
        self.__textures = textures
        self.__sprites = sprites
        self.__dimensions = dimensions
        self.__walkable_textures = walkable_textures

    # Properties
    @property
    def textures(self) -> dict:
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
                scanner.append((text, y, y))
        return scanner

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
        """ Returns True if a chef placed at (chef_x, chef_y) would touch a
        texture that is not walkable """
        height = self.__dimensions["sprite_height"]
        width = self.__dimensions["sprite_width"]
        collition = False
        for element in self.scan: # This loop covers for each list inside "textures", each element
            # The chef (16x16) touches this texture (16x16) if both squares overlap
            touches = x < element[1] + width and element[1] < x + width and y < element[2] + height and element[2] < y + height
            if touches and element[0] not in self.__walkable_textures:
                collition = True
        return collition