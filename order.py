class Order:
    '''Stores a customer's recipe order and its remaining time.'''
    def __init__(self, customer_order: str, time_left: int):
        '''Creates an order with one of the recipes and the max time you can spen on it'''
        self.__customer_order = customer_order
        self.__time_left = time_left

    @property
    def customer_order(self) -> str:
        return self.__customer_order

    @property
    def time_left(self) -> int:
        return self.__time_left

    def decrease_time(self):
        '''To reduce the timer of each order'''
        if self.__time_left > 0:
            self.__time_left -= 1