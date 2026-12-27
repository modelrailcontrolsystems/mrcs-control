"""
Created on 27 Dec 2026

@author: Bruno Beloff (bbeloff@me.com)

python -m unittest -v unit/messaging/test_mq_connection_exception.py
"""

import unittest

from pika.exceptions import AMQPConnectionError, AMQPError, ChannelClosedByBroker

from mrcs_control.messaging.mq_connection_exception import MQConnectionException
from mrcs_core.test_support.mrcs_test_case import MRCSTestCase


# --------------------------------------------------------------------------------------------------------------------

class TestMQConnectionException(MRCSTestCase):

    def test_is_amqp_error(self):
        obj1 = MQConnectionException(AMQPConnectionError())
        self.assertIsInstance(obj1, AMQPError)


    def test_str_with_text(self):
        reason = ChannelClosedByBroker(405, 'RESOURCE_LOCKED')
        obj1 = MQConnectionException(reason)
        self.assertEqual("ChannelClosedByBroker:(405, 'RESOURCE_LOCKED')", str(obj1))
        self.assertIs(reason, obj1.reason)


    def test_str_without_text(self):
        obj1 = MQConnectionException(AMQPConnectionError())
        self.assertEqual('AMQPConnectionError', str(obj1))


# --------------------------------------------------------------------------------------------------------------------

if __name__ == "__main__":
    unittest.main()
