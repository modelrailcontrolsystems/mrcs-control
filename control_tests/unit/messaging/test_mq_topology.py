"""
Created on 5 Aug 2026

@author: Bruno Beloff (bbeloff@me.com)

python -m unittest -v unit/messaging/test_mq_topology.py

https://realpython.com/python-testing/
https://www.jetbrains.com/help/pycharm/creating-tests.html
"""

import unittest

from mrcs_control.messaging.mq_topology import MQMode, MQTopology
from mrcs_core.equipment.equipment_enums import EquipmentType
from mrcs_core.equipment.equipment_identity import EquipmentIdentifier
from mrcs_core.test_support.mrcs_test_case import MRCSTestCase


# --------------------------------------------------------------------------------------------------------------------

class TestMQTopology(MRCSTestCase):

    def test_common_durable_shared(self):
        obj1 = MQTopology.COMMON_DURABLE_SHARED
        obj2 = EquipmentIdentifier(EquipmentType.CRT, 1, 2)
        obj3 = obj1.value.queue_name(MQMode.TEST, obj2)
        self.assertEqual('MQMode.QueueConfiguration:{unique_name:False, durable:True, exclusive:False, '
                         'queue_name:mrcs.test.CRT.001.002}', str(obj1.value))
        self.assertEqual('mrcs.test.CRT.001.002', str(obj3))


    def test_unique_ephemeral_exclusive(self):
        obj1 = MQTopology.UNIQUE_EPHEMERAL_EXCLUSIVE
        obj2 = EquipmentIdentifier(EquipmentType.CRT, 1, 2)
        obj3 = obj1.value.queue_name(MQMode.TEST, obj2)
        self.assertStartsWith(str(obj3), 'mrcs.test.CRT.001.002')
        self.assertTrue(len(str(obj3)) == 54)


    def test_common_ephemeral_exclusive(self):
        obj1 = MQTopology.COMMON_EPHEMERAL_EXCLUSIVE
        obj2 = EquipmentIdentifier(EquipmentType.CRT, 1, 2)
        obj3 = obj1.value.queue_name(MQMode.TEST, obj2)
        self.assertEqual('MQMode.QueueConfiguration:{unique_name:False, durable:False, exclusive:True, '
                         'queue_name:mrcs.test.CRT.001.002}', str(obj1.value))
        self.assertEqual('mrcs.test.CRT.001.002', str(obj3))


# --------------------------------------------------------------------------------------------------------------------

if __name__ == "__main__":
    unittest.main()
