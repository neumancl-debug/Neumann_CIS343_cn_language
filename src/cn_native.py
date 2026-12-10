import time
from error_handling import RuntimeError
from cn_function import Callable


class CNNativeClock(Callable):

    def arity(self):
        return 0

    def call(self, interpreter, arguments):
        return time.time()

    def __str__(self):
        return "<native fn>"

class CNError(Callable):

    def arity(self):
        return 1

    def call(self, interpreter, arguments, paren):
        message = str(arguments[0])
        raise RuntimeError(paren, message)

    def __str__(self):
        return "<native error fn>"

class CNNativeIsNumber(Callable):
    def arity(self):
        return 1

    def call(self, interpreter, arguments, paren):
        value = arguments[0]

        return type(value) in (int, float)