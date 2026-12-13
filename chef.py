class Chef:
    """ This class represents a chef controlled by the player """
    def __init__(self, x: int, y: int, pos: str, configuration: dict, dimensions: dict, service_board_height: int):
        """ Init method of the chef class
        :param x: the x of the chef
        :param y: the y of the chef
        :param pos: the position of the chef (upper or lower)
        :param configuration: the coordinates in the image bank of every sprite of the chefs
        :param dimensions: the sizes of the sprites used for this class
        :param service_board_height: the height of the service board, where the kitchen starts
        """

        # Setting the attributes
        self.x = x
        self.y = y
        self.__configuration = configuration
        self.__dimensions = dimensions
        self.__service_board_height = service_board_height

        # Initially the chef will have no dish
        self.__dish = None

        # Initially the chef will be facing down
        self.__direction = "down"

        # The position attribute will be private, as it will not change, so we will not create a setter for it. As a result, we have to check its values here
        POSITIONS = ("upper", "lower")
        if not isinstance(pos, str):
            raise TypeError("The position must be a string")
        elif pos.lower() not in POSITIONS:
            raise ValueError("The valid positions are " + str(POSITIONS))
        else:
            self.__POSITION = pos.lower()

        # Attributes to change the sprite of the chef while walking (animation)
        self.__walking = False # True while the chef is moving
        self.__walk_frame = False # Which chef to show
        self.__walk_counter = 0 # The steps made since the sprite changed

    # Properties
    @property
    def x(self) -> int:
        """Chef's horizontal position."""
        return self.__x

    @property
    def y(self) -> int:
        """Chef's vertical position."""
        return self.__y

    @property
    def direction(self) -> str:
        """ Read only: the direction only changes when the chef moves """
        return self.__direction
    
    @property
    def image(self) -> tuple:
        """ The image will be a read only attribute, that will depend initially on the POSITION
        The initial sprite will be always the same, so no parameter is needed
        In Pyxel the image is a tuple with the coordinates of the image in the image bank.
        The tuple is (image_bank, starting_x, starting_y, horizontal_size, vertical_size)
        We make image a read only calculated property. 
        """
        if self.__POSITION == "upper":
            which_chef = "Chef1"
        else:
            which_chef = "Chef2"

        width = self.__dimensions["sprite_width"]
        if self.direction == "left":
            width = -width

        # Chef carrying a dish sprite
        if self.has_dish:
            is_acting = "act"
        else:
            is_acting = "noact"

        # Walking animation
        if self.__walking and self.__walk_frame:
            is_walking = "walk"
        else:
            is_walking = "nowalk"
        chef_key = f"{which_chef}_{self.direction}_{is_acting}_{is_walking}"
        image_position = self.__configuration.get(chef_key)
        result = (0, image_position[0], image_position[1], width, self.__dimensions["sprite_height"])
        return result
    
    @property
    def has_dish(self) -> bool:
        """ Read only: an attribute that informs if the chef carries a dish. Returns True if it does so """
        return self.__dish is not None

    @property
    def dish(self):
        """ Read only: the Dish the chef carries """
        if self.__dish is None:
            raise ValueError("The chef has no dish")
        return self.__dish

    @property
    def facing_tile(self) -> tuple:
        """ Read only: returns the row and column of the kitchen tile the chef is facing (corresponds to the layout from the json file) """
        # The size of a tile is the size of a sprite
        tile_width = self.__dimensions["sprite_width"]
        tile_height = self.__dimensions["sprite_height"]

        # Tile where the chef is. We use the centre of the sprite because the chef moves pixel by pixel. 
        # The kitchen starts below the service board, so we subtract its height
        column = (self.x + tile_width // 2) // tile_width
        row = (self.y - self.__service_board_height + tile_height // 2) // tile_height

        # We move one tile in the direction the chef is facing
        if self.direction == "up":
            row -= 1
        elif self.direction == "down":
            row += 1
        elif self.direction == "left":
            column -= 1
        elif self.direction == "right":
            column += 1
        return (row, column)

    # Setters
    @x.setter
    def x(self, x: int):
        if not isinstance(x, int):
            raise TypeError("The x position must be an int")
        elif x < 0:
            raise ValueError("The x position cannot be negative")
        else:
            self.__x = x

    @y.setter
    def y(self, y: int):
        if not isinstance(y, int):
            raise TypeError("The y position must be an int")
        elif y < 0:
            raise ValueError("The y position cannot be negative")
        else:
            self.__y = y

    # Methods
    def move(self, direction: str, board_x_size: int, board_y_size: int, blocked: bool):
        """
        This method moves the chef through the board.
        :param direction: a string which can be 'left', 'right', 'up' or 'down'
        :param board_x_size: the horizontal size of the board, to check the limits
        :param board_y_size: the vertical size of the board, to check the limits
        :param blocked: True if the chef would touch a texture that is not walkable
        """
        # Saving the x and y positions to check if the chef has walked later
        old_x = self.x
        old_y = self.y
        DIRECTIONS = ("left", "right", "up", "down")

        # Checking the type and value of the parameters
        if not isinstance(direction, str):
            raise TypeError("The direction must be a string")
        elif not isinstance(board_x_size, int):
            raise TypeError("The board_x_size must be an integer")
        elif board_x_size < 1:
            raise ValueError("The board_x_size must be a positive integer")
        elif not isinstance(board_y_size, int):
            raise TypeError("The board_y_size must be an integer")
        elif board_y_size < 1:
            raise ValueError("The board_y_size must be a positive integer")
        elif direction.lower() not in DIRECTIONS:
            raise ValueError("The direction must be 'left', 'right', 'up' or 'down'")
        elif not isinstance(blocked, bool):
            raise TypeError("The blocked parameter must be a boolean")
        
        # We convert the direction to lower case to avoid problems with upper case letters
        direction = direction.lower()
        self.__direction = direction
        
        # The (0, 0) position of the chef is the top left corner of the sprite. 
        # We can move the chef to the right if the rightmost x-coordinate of the chef is less than the board size. 
        # It will be the x-coordinate of the chef plus the width of the sprite. 
        # The width of the sprite is the 4th element of the image tuple.
        if not blocked:
            if direction == "right" and self.x + self.__dimensions["sprite_width"] < board_x_size:
                self.x += 1
            # We can move the chef to the left if its x-coordinate is > 0
            elif direction == "left" and self.x > 0:
                self.x -= 1
            elif direction == "down" and self.y + self.__dimensions["sprite_height"] < board_y_size:
                self.y += 1
            elif direction == "up" and self.y > 0:
                self.y -= 1

        # Introducing the walking animation only if the chef moved
        if self.x != old_x or self.y != old_y:
            self.__walking = True
            self.__walk_counter += 1
            # Every 5 frames walking, the sprite changes
            if self.__walk_counter == 5:
                self.__walk_frame = not self.__walk_frame
                self.__walk_counter = 0
        else:
            self.not_walking()

    def not_walking(self):
        """ When the chef is no walking """
        self.__walking = False
        self.__walk_frame = False
        self.__walk_counter = 0

    def take_dish(self, dish):
        """ The chef takes a dish in their hands (from a station)
        :param dish: the Dish object the chef carries
        """
        # A chef can only carry one dish at a time
        if self.has_dish:
            raise ValueError("The chef already has a dish")
        self.__dish = dish

    def leave_dish(self):
        """ The chef leaves the dish they carry, so it can be put on a station
        :return: the Dish object the chef leaves
        """
        # self.dish raises an error if the chef has no dish
        dish = self.dish
        self.__dish = None
        return dish

    def reset(self, x: int, y: int):
        """ Moves the chef to the starting position without a dish """
        self.x = x
        self.y = y
        self.__direction = "down"
        self.__dish = None
        self.not_walking()