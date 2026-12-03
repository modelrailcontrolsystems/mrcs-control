"""
Created on 20 Dec 2025

@author: Bruno Beloff (bbeloff@me.com)

python -m unittest -v unit/operations/message/test_message_widen.py

https://realpython.com/python-testing/
https://www.jetbrains.com/help/pycharm/creating-tests.html
"""

import unittest

from mrcs_control.operations.recorder.persistent_message import PersistentMessage
from mrcs_core.equipment.equipment_identity import EquipmentFilter, EquipmentIdentifier
from mrcs_core.messaging.message import Message
from mrcs_core.messaging.routing_key import PublicationRoutingKey
from mrcs_core.test_support.mrcs_test_case import MRCSTestCase


# --------------------------------------------------------------------------------------------------------------------

class TestMessageWiden(MRCSTestCase):

    def test_construct(self):
        source = EquipmentIdentifier.construct_from_jdict('BOS.01.02')
        target = EquipmentFilter.construct_from_jdict('MPU.*.*')
        rk = PublicationRoutingKey(source, target)
        obj1 = Message(rk, 'hello', origin='12345678')
        self.assertEqual('Message:{origin:12345678, routing_key:PublicationRoutingKey:{'
                         'source:EquipmentIdentifier:{equipment_type:BOS, sector_number:1, serial_number:2}, '
                         'target:EquipmentFilter:{equipment_type:MPU, sector_number:None, serial_number:None}}, '
                         'body:hello}', str(obj1))


    def test_widen(self):
        source = EquipmentIdentifier.construct_from_jdict('BOS.01.02')
        target = EquipmentFilter.construct_from_jdict('MPU.*.*')
        rk = PublicationRoutingKey(source, target)
        obj1 = Message(rk, 'hello', origin='12345678')
        obj2 = PersistentMessage.narrow(obj1)
        self.assertEqual('PersistentMessage:{origin:12345678, routing_key:PublicationRoutingKey:{'
                         'source:EquipmentIdentifier:{equipment_type:BOS, sector_number:1, serial_number:2}, '
                         'target:EquipmentFilter:{equipment_type:MPU, sector_number:None, serial_number:None}}, '
                         'body:hello}',
                         str(obj2))


# --------------------------------------------------------------------------------------------------------------------

if __name__ == "__main__":
    unittest.main()
