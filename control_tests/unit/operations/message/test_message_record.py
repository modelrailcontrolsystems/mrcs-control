"""
Created on 16 Nov 2025

@author: Bruno Beloff (bbeloff@me.com)

python -m unittest -v unit/operations/message/test_message_record.py

https://realpython.com/python-testing/
https://www.jetbrains.com/help/pycharm/creating-tests.html
"""

import json
import unittest
from datetime import timezone
from zoneinfo import ZoneInfo

from mrcs_control.operations.recorder.persistent_message_record import PersistentMessageRecord
from mrcs_core.data.iso_datetime import ISODatetime
from mrcs_core.data.json import JSONify
from mrcs_core.equipment.equipment_identity import EquipmentFilter, EquipmentIdentifier
from mrcs_core.messaging.routing_key import PublicationRoutingKey
from mrcs_core.operations.recorder.message_record import MessageRecord
from mrcs_core.test_support.mrcs_test_case import MRCSTestCase


# --------------------------------------------------------------------------------------------------------------------

class TestMessageRecord(MRCSTestCase):

    def test_construct(self):
        rec = ISODatetime(2025, month=12, day=31, hour=6, minute=0, tzinfo=timezone.utc)
        source = EquipmentIdentifier.construct_from_jdict('BOS.01.02')
        target = EquipmentFilter.construct_from_jdict('MPU.*.*')
        rk = PublicationRoutingKey(source, target)
        obj1 = MessageRecord(1, rec, rk, 'hello', '12345678')
        self.assertEqual('MessageRecord:{uid:1, rec:ISODatetime:{2025-12-31T06:00:00.000+00:00}, origin:12345678, '
                         'routing_key:PublicationRoutingKey:{source:EquipmentIdentifier:{equipment_type:BOS, '
                         'sector_number:1, serial_number:2}, target:EquipmentFilter:{equipment_type:MPU, '
                         'sector_number:None, serial_number:None}}, body:hello}', str(obj1))


    def test_construct_from_jdict(self):
        obj1 = MessageRecord.construct_from_jdict(json.loads('{"uid": 1, "rec": "2025-08-26T02:23:45.678+01:00", '
                                                             '"origin": "12345678", "routing": "BOS.001.002.MPU.*.*", '
                                                             '"body": "hello"}'))
        self.assertEqual('MessageRecord:{uid:1, rec:ISODatetime:{2025-08-26T02:23:45.678+01:00}, origin:12345678, '
                         'routing_key:PublicationRoutingKey:{source:EquipmentIdentifier:{equipment_type:BOS, '
                         'sector_number:1, serial_number:2}, target:EquipmentFilter:{equipment_type:MPU, '
                         'sector_number:None, serial_number:None}}, body:hello}', str(obj1))


    def test_construct_from_db(self):
        ISODatetime.set_local_zone(ZoneInfo('Europe/London'))
        row = [1, '2025-08-26 01:23:45.678', '12345678', 'BOS.001.002', 'MPU.*.*', '"hello"']
        obj1 = PersistentMessageRecord.construct_from_db(row)

        self.assertEqual('PersistentMessageRecord:{uid:1, rec:ISODatetime:{2025-08-26T02:23:45.678+01:00}, '
                         'origin:12345678, routing_key:PublicationRoutingKey:{source:EquipmentIdentifier:{'
                         'equipment_type:BOS, sector_number:1, serial_number:2}, '
                         'target:EquipmentFilter:{equipment_type:MPU, sector_number:None, serial_number:None}}, '
                         'body:hello}', str(obj1))


    def test_eq(self):
        obj1 = MessageRecord.construct_from_jdict(json.loads('{"uid": 1, "rec": "2025-08-26T02:23:45.678+01:00", '
                                                             '"origin": "12345678", '
                                                             '"routing": "BOS.001.002.MPU.*.*", "body": "hello"}'))
        obj2 = MessageRecord.construct_from_jdict(json.loads('{"uid": 1, "rec": "2025-08-26T02:23:45.678+01:00", '
                                                             '"origin": "12345678", '
                                                             '"routing": "BOS.001.002.MPU.*.*", "body": "hello"}'))
        self.assertEqual(True, obj1 == obj2)


    def test_neq(self):
        obj1 = MessageRecord.construct_from_jdict(json.loads('{"uid": 1, "rec": "2025-08-26T02:23:45.678+01:00", '
                                                             '"origin": "12345678", '
                                                             '"routing": "BOS.001.002.MPU.*.*", "body": "hello"}'))
        obj2 = MessageRecord.construct_from_jdict(json.loads('{"uid": 1, "rec": "2025-08-26T02:23:45.678+01:00", '
                                                             '"origin": "12345678", '
                                                             '"routing": "BOS.001.002.MPU.*.*", "body": "hello!"}'))
        self.assertEqual(False, obj1 == obj2)


    def test_lt(self):
        obj1 = MessageRecord.construct_from_jdict(json.loads('{"uid": 1, "rec": "2025-08-26T02:23:45.678+01:00", '
                                                             '"origin": "12345678", '
                                                             '"routing": "BOS.001.002.MPU.*.*", "body": "hello"}'))
        obj2 = MessageRecord.construct_from_jdict(json.loads('{"uid": 2, "rec": "2025-08-26T02:23:45.678+01:00", '
                                                             '"routing": "BOS.001.002.MPU.*.*", "body": "hello"}'))
        self.assertEqual(True, obj1 < obj2)


    def test_nlt(self):
        obj1 = MessageRecord.construct_from_jdict(json.loads('{"uid": 2, "rec": "2025-08-26T02:23:45.678+01:00", '
                                                             '"origin": "12345678", '
                                                             '"routing": "BOS.001.002.MPU.*.*", "body": "hello"}'))
        obj2 = MessageRecord.construct_from_jdict(json.loads('{"uid": 1, "rec": "2025-08-26T02:23:45.678+01:00", '
                                                             '"origin": "12345678", '
                                                             '"routing": "BOS.001.002.MPU.*.*", "body": "hello"}'))
        self.assertEqual(False, obj1 < obj2)


    def test_as_json(self):
        obj1 = MessageRecord.construct_from_jdict(json.loads('{"uid": 1, "rec": "2025-08-26T02:23:45.678+01:00", '
                                                             '"origin": "12345678", '
                                                             '"routing": "BOS.001.002.MPU.*.*", "body": "hello"}'))
        self.assertEqual('{"uid": 1, "rec": "2025-08-26T02:23:45.678+01:00", "origin": "12345678", '
                         '"routing": "BOS.001.002.MPU.*.*", "body": "hello"}', JSONify.dumps(obj1))


# --------------------------------------------------------------------------------------------------------------------

if __name__ == "__main__":
    unittest.main()
