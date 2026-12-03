"""
Created on 15 Nov 2025

@author: Bruno Beloff (bbeloff@me.com)

python -m unittest -v unit/messaging/test_message.py

https://realpython.com/python-testing/
https://www.jetbrains.com/help/pycharm/creating-tests.html
"""

import unittest

from mrcs_control.operations.recorder.persistent_message import PersistentMessage
from mrcs_core.data.json import JSONify
from mrcs_core.test_support.mrcs_test_case import MRCSTestCase


# --------------------------------------------------------------------------------------------------------------------

class TestMessage(MRCSTestCase):
    __jdict1 = None
    __jdict2 = None
    __jdict3 = None


    @classmethod
    def setUpClass(cls):
        cls.__jdict1 = cls.load_json('hello.json')
        cls.__jdict2 = cls.load_json('goodbye.json')
        cls.__jdict3 = cls.load_json('one_two.json')


    def test_construct_from_jdict(self):
        obj1 = PersistentMessage.construct_from_jdict(self.__jdict1)
        self.assertEqual('PersistentMessage:{origin:12345678, routing_key:PublicationRoutingKey:'
                         '{source:EquipmentIdentifier:{equipment_type:TST, sector_number:1, serial_number:2}, '
                         'target:EquipmentFilter:{equipment_type:MPU, sector_number:1, serial_number:100}}, '
                         'body:hello}', str(obj1))


    def test_jdict(self):
        obj1 = PersistentMessage.construct_from_jdict(self.__jdict3)
        self.assertEqual({'origin': '12345678', 'routing': 'TST.001.002.MPU.001.100', 'body': (1, 2)},
                         obj1.as_jdict())


    def test_eq(self):
        obj1 = PersistentMessage.construct_from_jdict(self.__jdict1)
        obj2 = PersistentMessage.construct_from_jdict(self.__jdict1)
        self.assertEqual(True, obj1 == obj2)


    def test_neq(self):
        obj1 = PersistentMessage.construct_from_jdict(self.__jdict1)
        obj2 = PersistentMessage.construct_from_jdict(self.__jdict2)
        self.assertEqual(False, obj1 == obj2)


    def test_lt(self):
        obj1 = PersistentMessage.construct_from_jdict(self.__jdict2)
        obj2 = PersistentMessage.construct_from_jdict(self.__jdict1)
        self.assertEqual(True, obj1 < obj2)


    def test_nlt(self):
        obj1 = PersistentMessage.construct_from_jdict(self.__jdict1)
        obj2 = PersistentMessage.construct_from_jdict(self.__jdict2)
        self.assertEqual(False, obj1 < obj2)


    def test_as_db(self):
        obj1 = PersistentMessage.construct_from_jdict(self.__jdict1)
        self.assertEqual(('12345678', 'TST.001.002', 'MPU.001.100', '"hello"'), obj1.as_db_insert())


    def test_as_json(self):
        obj1 = PersistentMessage.construct_from_jdict(self.__jdict1)
        self.assertEqual('{"origin": "12345678", "routing": "TST.001.002.MPU.001.100", "body": "hello"}',
                         JSONify.dumps(obj1))


# --------------------------------------------------------------------------------------------------------------------

if __name__ == "__main__":
    unittest.main()
