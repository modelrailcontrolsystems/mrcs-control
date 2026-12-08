"""
Created on 7 Dec 2026

@author: Bruno Beloff (bbeloff@me.com)

python -m unittest -v unit/equipment/motive_power_unit/test_mpu_telemetry.py

https://realpython.com/python-testing/
https://www.jetbrains.com/help/pycharm/creating-tests.html
"""

import unittest

from mrcs_control.equipment.motive_power_unit.persistent_mpu_telemetry import PersistentMPUTelemetry
from mrcs_control.test.db_test_case import DbTestCase
from mrcs_core.equipment.block.block_enums import BlockHeading
from mrcs_core.equipment.motive_power_unit.mpu_telemetry import MPUTelemetry


# --------------------------------------------------------------------------------------------------------------------

class TestMPUTelemetry(DbTestCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.__setup_db()


    @classmethod
    def tearDownClass(cls):
        cls.__setup_db()
        super().tearDownClass()


    @classmethod
    def __setup_db(cls):
        PersistentMPUTelemetry.recreate_tables()
        cls.__save_telemetry('MPU1', 'BLK1')
        cls.__save_telemetry('MPU2', 'BLK2')


    def __find(self, mpu_label: str) -> PersistentMPUTelemetry:
        obj = PersistentMPUTelemetry.find(mpu_label)
        if obj is None:
            self.fail(f'mpu_label {mpu_label} not found')

        return obj


    @classmethod
    def __save_telemetry(cls, mpu_label: str, block_label: str) -> PersistentMPUTelemetry:
        obj = PersistentMPUTelemetry(mpu_label, block_label, 123, 0.0, BlockHeading.UP)
        obj.save()

        return obj


    # ----------------------------------------------------------------------------------------------------------------
    # each test resets the tables, so that tests that modify the DB do not affect those that follow

    def test_setup(self):
        self.__setup_db()
        objs = PersistentMPUTelemetry.find_all()
        self.assertEqual(2, len(objs))


    def test_find_all(self):
        self.__setup_db()
        labels = [obj.mpu_label for obj in PersistentMPUTelemetry.find_all()]
        self.assertEqual(['MPU1', 'MPU2'], labels)


    def test_find(self):
        self.__setup_db()
        obj1 = PersistentMPUTelemetry.find('MPU1')
        self.assertEqual('MPUTelemetry:{mpu_label:MPU1, block_label:BLK1, position:123, speed:0.0, '
                         'heading:UP{1}}', str(obj1))


    def test_find_not_found(self):
        self.__setup_db()
        obj1 = PersistentMPUTelemetry.find('junk')
        self.assertIsNone(obj1)


    # ----------------------------------------------------------------------------------------------------------------

    # noinspection unresolved-references
    def test_update(self):
        self.__setup_db()
        obj1 = PersistentMPUTelemetry.find('MPU1')
        obj1.update('BLK3', 1, 12.3, BlockHeading.DOWN)
        obj1.save()
        obj2 = PersistentMPUTelemetry.find('MPU1')
        self.assertEqual('MPUTelemetry:{mpu_label:MPU1, block_label:BLK3, position:1, speed:44.28, '
                         'heading:DOWN{2}}', str(obj2))


    # noinspection unresolved-references
    def test_delete(self):
        self.__setup_db()
        obj1 = PersistentMPUTelemetry.find('MPU1')
        self.assertEqual('MPUTelemetry:{mpu_label:MPU1, block_label:BLK1, position:123, speed:0.0, '
                         'heading:UP{1}}', str(obj1))

        PersistentMPUTelemetry.delete('MPU1')
        obj2 = PersistentMPUTelemetry.find('MPU1')
        self.assertIsNone(obj2)


    # noinspection unresolved-references
    def test_delete_fail(self):
        self.__setup_db()
        obj1 = PersistentMPUTelemetry.find('MPU1')
        self.assertEqual('MPUTelemetry:{mpu_label:MPU1, block_label:BLK1, position:123, speed:0.0, '
                         'heading:UP{1}}', str(obj1))

        PersistentMPUTelemetry.delete('MPUX')
        obj2 = PersistentMPUTelemetry.find('MPU1')
        self.assertEqual('MPUTelemetry:{mpu_label:MPU1, block_label:BLK1, position:123, speed:0.0, '
                         'heading:UP{1}}', str(obj2))


    # ----------------------------------------------------------------------------------------------------------------

    def test_narrow(self):
        obj1 = MPUTelemetry('MPU1', 'BLK1', 123, 0.0, BlockHeading.UP)
        obj2 = PersistentMPUTelemetry.narrow(obj1)
        self.assertIsInstance(obj2, PersistentMPUTelemetry)
        self.assertEqual(obj1, obj2)


    def test_type_name(self):
        self.assertEqual('MPUTelemetry', PersistentMPUTelemetry.type_name())


# --------------------------------------------------------------------------------------------------------------------

if __name__ == "__main__":
    unittest.main()
