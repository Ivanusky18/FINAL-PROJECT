class Order:
    """ Stores a customer's recipe order and its remaining time """
    def __init__(self, customer_order: str, time_left: int):
        """ Creates an order with one of the recipes and the max time you can spend on it
        :param customer_order: the name of the recipe the chefs have to prepare
        :param time_left: the seconds the chefs have to serve the order
        """

        # Setting the attributes
        self.__customer_order = customer_order
        self.__time_left = time_left

    # Properties
    @property
    def customer_order(self) -> str:
        """ Read only: the name of the recipe for the order """
        return self.__customer_order

    @property
    def time_left(self) -> int:
        """ Read only: the seconds left to serve the order  """
        return self.__time_left

    # Methods 
    def decrease_time(self):
        """ To reduce second by second the timer of each order """
        if self.__time_left > 0:
            self.__time_left -= 1