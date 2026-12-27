"""
Created on 27 Dec 2026

@author: Bruno Beloff (bbeloff@me.com)

Raised when an async messaging node loses its broker connection without having requested it - for example, when
the broker refuses access to an exclusive queue, or the broker is unavailable
"""

from pika.exceptions import AMQPError


# --------------------------------------------------------------------------------------------------------------------

class MQConnectionException(AMQPError):
    """
    an unrequested loss of the broker connection
    """

    def __init__(self, reason):
        super().__init__(reason)
        self.__reason = reason


    # ----------------------------------------------------------------------------------------------------------------

    @property
    def reason(self):
        return self.__reason


    # ----------------------------------------------------------------------------------------------------------------

    def __str__(self, *args, **kwargs):
        # some pika exceptions have no text - the class name always identifies the cause
        text = str(self.reason)
        name = self.reason.__class__.__name__

        return f'{name}:{text}' if text else name
