"""
Created on 29 Nov 2025

@author: Bruno Beloff (bbeloff@me.com)

python -m unittest -v unit/equipment/block/test_block_persistence.py

https://realpython.com/python-testing/
https://www.jetbrains.com/help/pycharm/creating-tests.html
"""

import unittest

from mrcs_control.equipment.block.persistent_block_occupant import PersistentBlockOccupant
from mrcs_control.equipment.block.persistent_block_status import PersistentBlockStatus
from mrcs_control.equipment.turnout.persistent_turnout_status import PersistentTurnoutStatus
from mrcs_control.test.db_test_case import DbTestCase
from mrcs_core.equipment.block.block_address import BlockAddress
from mrcs_core.equipment.block.block_enums import BlockVoltage
from mrcs_core.equipment.block.block_id import BlockID
from mrcs_core.equipment.block.block_occupant import BlockOccupant
from mrcs_core.equipment.block.block_report import BlockOccupancyReport, BlockVoltageReport
from mrcs_core.equipment.block.block_status import BlockStatus
from mrcs_core.layout.layout import Layout
from mrcs_core.navigation.navigation import Heading, Orientation


# --------------------------------------------------------------------------------------------------------------------

class TestBlockPersistence(DbTestCase):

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
        PersistentBlockStatus.recreate_tables()

        layout = cls.load_jsonable(Layout, 'test_001_layout.json')

        for block in layout.block_abstract().items:
            PersistentBlockStatus.narrow(block).save()

        for turnout in layout.turnout_abstract().items:
            PersistentTurnoutStatus.narrow(turnout).save()


    def __find(self, label: str) -> PersistentBlockStatus:
        obj = PersistentBlockStatus.find(label)
        if obj is None:
            self.fail(f'block {label} not found')

        return obj


    # ----------------------------------------------------------------------------------------------------------------
    # each test resets the tables, so that tests that modify the DB do not affect those that follow

    def test_setup(self):
        self.__setup_db()
        objs = PersistentBlockStatus.find_all()
        self.assertEqual(16, len(objs))


    def test_find_all_order(self):
        self.__setup_db()
        labels = [obj.label for obj in PersistentBlockStatus.find_all()]
        self.assertEqual(sorted(labels), labels)


    def test_find(self):
        self.__setup_db()
        obj = PersistentBlockStatus.find('BS02')
        self.assertIsNotNone(obj)
        # noinspection unresolved-references
        self.assertEqual('BS02', obj.label)


    def test_find_not_found(self):
        self.__setup_db()
        obj = PersistentBlockStatus.find('junk')
        self.assertIsNone(obj)


    def test_exists(self):
        self.__setup_db()
        exists = PersistentBlockStatus.exists('BS02')
        self.assertTrue(exists)


    def test_not_exists(self):
        self.__setup_db()
        exists = PersistentBlockStatus.exists('junk')
        self.assertFalse(exists)


    def test_turnouts(self):
        self.__setup_db()
        obj = self.__find('BS02')
        turnouts = obj.turnouts
        self.assertEqual(1, len(turnouts))
        self.assertEqual('TE01', turnouts[0].label)


    def test_turnouts_empty(self):
        self.__setup_db()
        obj = self.__find('BS01')
        self.assertEqual([], obj.turnouts)


    def test_save_new(self):
        self.__setup_db()
        address = BlockAddress(7, 1)
        voltage_rec_time = 123456.1234
        occupant_rec_time = 123456.7891

        obj1 = PersistentBlockStatus('BX01', address, Heading.UP,
                                     BlockVoltage.OCCUPIED_WITH_VOLTAGE, voltage_rec_time,
                                     BlockOccupant(17767, Orientation.BACKWARDS, occupant_rec_time),
                                     BlockOccupant(4660, Orientation.FORWARDS, occupant_rec_time))
        obj1.save()

        obj2 = PersistentBlockStatus.find('BX01')
        self.assertEqual(obj1, obj2)
        self.assertEqual(17, len(PersistentBlockStatus.find_all()))


    def test_save_replace(self):
        self.__setup_db()
        voltage_rec_time = 123456.1234
        occupant_rec_time = 123456.7891

        obj1 = self.__find('BS01')
        obj2 = PersistentBlockStatus(obj1.label, obj1.address, Heading.DOWN,
                                     BlockVoltage.FREE_WITH_VOLTAGE, voltage_rec_time,
                                     BlockOccupant(3, Orientation.FORWARDS, occupant_rec_time))
        obj2.save()

        obj3 = PersistentBlockStatus(obj1.label, obj1.address, Heading.UP,
                                     BlockVoltage.OCCUPIED_WITH_VOLTAGE, voltage_rec_time,
                                     BlockOccupant(4, Orientation.BACKWARDS, occupant_rec_time))
        obj3.save()

        obj4 = PersistentBlockStatus.find('BS01')
        self.assertEqual(obj3, obj4)  # previous occupants have been removed
        self.assertEqual(16, len(PersistentBlockStatus.find_all()))


    def test_save_cascades_turnouts(self):
        self.__setup_db()
        voltage_rec_time = 123456.1234

        obj1 = self.__find('BS02')
        obj2 = PersistentBlockStatus(obj1.label, obj1.address, Heading.UP, BlockVoltage.OCCUPIED_WITH_VOLTAGE,
                                     voltage_rec_time)
        obj2.save()  # REPLACE deletes the block's turnouts by cascade

        self.assertIsNone(PersistentTurnoutStatus.find('TE01'))
        self.assertEqual([], obj2.turnouts)


    def test_save_duplicate_address(self):
        self.__setup_db()
        voltage_rec_time = 123456.1234

        obj1 = self.__find('BS01')
        obj2 = PersistentBlockStatus('BX01', obj1.address, Heading.UP, BlockVoltage.UNKNOWN, voltage_rec_time)
        obj2.save()  # REPLACE resolves the UNIQUE address conflict

        self.assertFalse(PersistentBlockStatus.exists('BS01'))
        self.assertTrue(PersistentBlockStatus.exists('BX01'))


    def test_find_all_with_occupants(self):
        self.__setup_db()
        voltage_rec_time = 123456.1234
        occupant_rec_time = 123456.7891

        obj1 = self.__find('BS03')
        obj2 = PersistentBlockStatus(obj1.label, obj1.address, obj1.heading, obj1.voltage, voltage_rec_time,
                                     BlockOccupant(3, Orientation.FORWARDS, occupant_rec_time),
                                     BlockOccupant(4, Orientation.BACKWARDS, occupant_rec_time))
        obj2.save()

        objs = {obj.label: obj for obj in PersistentBlockStatus.find_all()}
        self.assertEqual(obj2, objs['BS03'])
        self.assertEqual([], objs['BS04'].occupants)


    def test_update_from_voltage(self):
        self.__setup_db()
        block_id = BlockID(BlockAddress(5, 4), 0x1234)
        rec_time = 123456.7891

        report = BlockVoltageReport(block_id, BlockVoltage.OCCUPIED_WITH_VOLTAGE, rec_time)

        obj1 = PersistentBlockStatus.update_from_voltage(report)
        self.assertEqual('BS02', obj1.label)
        self.assertEqual(BlockVoltage.OCCUPIED_WITH_VOLTAGE, obj1.voltage)

        obj2 = PersistentBlockStatus.find('BS02')
        self.assertEqual(obj1, obj2)


    def test_update_from_voltage_preserves_occupants(self):
        self.__setup_db()
        voltage_rec_time = 123456.1234
        occupant_rec_time = 123456.7891

        obj1 = self.__find('BS02')
        obj2 = PersistentBlockStatus(obj1.label, obj1.address, obj1.heading, obj1.voltage, voltage_rec_time,
                                     BlockOccupant(3, Orientation.FORWARDS, occupant_rec_time))
        obj2.save()

        block_id = BlockID(obj1.address, 0x1234)
        rec_time = 123456.7891

        report = BlockVoltageReport(block_id, BlockVoltage.OCCUPIED_NO_VOLTAGE, rec_time)
        obj3 = PersistentBlockStatus.update_from_voltage(report)
        self.assertEqual(obj2.occupants, obj3.occupants)


    def test_update_from_voltage_not_found(self):
        self.__setup_db()
        block_id = BlockID(BlockAddress(9, 9), 0x1234)
        rec_time = 123456.7891

        report = BlockVoltageReport(block_id, BlockVoltage.OCCUPIED_WITH_VOLTAGE, rec_time)

        with self.assertRaises(KeyError):
            PersistentBlockStatus.update_from_voltage(report)


    def test_update_from_block_occupancy_report(self):
        self.__setup_db()
        rec_time = 123456.7891

        occupants = [BlockOccupant(4660, Orientation.FORWARDS, rec_time),
                     BlockOccupant(17767, Orientation.BACKWARDS, rec_time)]
        report = BlockOccupancyReport(BlockID(BlockAddress(5, 4), 0x1234), 1, occupants)

        obj1 = PersistentBlockStatus.update_from_block_occupancy_report(report, True)
        self.assertEqual('BS02', obj1.label)
        self.assertEqual(occupants, obj1.occupants)

        obj2 = PersistentBlockStatus.find('BS02')
        self.assertEqual(2, len(obj1.occupants))
        self.assertEqual(obj1, obj2)


    def test_update_from_block_occupancy_report_appends(self):
        self.__setup_db()
        rec_time = 123456.7891

        occupants = [BlockOccupant(4660, Orientation.FORWARDS, rec_time),
                     BlockOccupant(17767, Orientation.BACKWARDS, rec_time)]
        report = BlockOccupancyReport(BlockID(BlockAddress(5, 4), 0x1234), 1, occupants)

        PersistentBlockStatus.update_from_block_occupancy_report(report, True)

        occupants = [BlockOccupant(5660, Orientation.FORWARDS, rec_time),
                     BlockOccupant(27767, Orientation.BACKWARDS, rec_time)]
        report = BlockOccupancyReport(BlockID(BlockAddress(5, 4), 0x1234), 1, occupants)

        obj1 = PersistentBlockStatus.update_from_block_occupancy_report(report, False)
        self.assertEqual('BS02', obj1.label)
        self.assertEqual(4, len(obj1.occupants))


    def test_update_from_block_occupancy_report_replaces(self):
        self.__setup_db()
        rec_time = 123456.7891

        address = BlockAddress(5, 4)

        report = BlockOccupancyReport(BlockID(address, 0x1234), 1,
                                      [BlockOccupant(3, Orientation.FORWARDS, rec_time)])
        PersistentBlockStatus.update_from_block_occupancy_report(report, True)

        report = BlockOccupancyReport(BlockID(address, 0x1234), 1, [])
        obj = PersistentBlockStatus.update_from_block_occupancy_report(report, True)
        self.assertEqual([], obj.occupants)


    def test_update_from_block_occupancy_report_not_found(self):
        self.__setup_db()
        report = BlockOccupancyReport(BlockID(BlockAddress(9, 9), 0x1234), 1, [])

        with self.assertRaises(KeyError):
            PersistentBlockStatus.update_from_block_occupancy_report(report, True)


    def test_delete_block(self):
        self.__setup_db()
        PersistentBlockStatus.delete_block('BS01')

        self.assertIsNone(PersistentBlockStatus.find('BS01'))
        self.assertEqual(15, len(PersistentBlockStatus.find_all()))


    def test_delete_block_cascades(self):
        self.__setup_db()
        address = BlockAddress(5, 4)
        id = BlockID(address, 0x1234)
        voltage_rec_time = 123456.1234
        occupant_rec_time = 123456.7891

        report = BlockOccupancyReport(id, 1,
                                      [BlockOccupant(3, Orientation.FORWARDS, occupant_rec_time)])
        PersistentBlockStatus.update_from_block_occupancy_report(report, True)

        PersistentBlockStatus.delete_block('BS02')

        self.assertIsNone(PersistentTurnoutStatus.find('TE01'))
        self.assertEqual([], PersistentTurnoutStatus.find_for_block('BS02'))

        # re-create the block - no orphaned occupants should re-appear
        PersistentBlockStatus('BS02', address, Heading.UNASSIGNED, BlockVoltage.UNKNOWN, voltage_rec_time).save()
        self.assertEqual([], self.__find('BS02').occupants)


    def test_delete_block_not_found(self):
        self.__setup_db()
        PersistentBlockStatus.delete_block('junk')
        self.assertEqual(16, len(PersistentBlockStatus.find_all()))


    def test_delete_occupants(self):
        self.__setup_db()
        rec_time = 123456.7891

        block_id = BlockID(BlockAddress(5, 4), 0x1234)
        report = BlockOccupancyReport(block_id, 1, [BlockOccupant(3, Orientation.FORWARDS, rec_time),
                                                    BlockOccupant(4, Orientation.BACKWARDS, rec_time)])
        PersistentBlockStatus.update_from_block_occupancy_report(report, True)

        PersistentBlockStatus.delete_occupants(block_id)

        obj = self.__find('BS02')  # the block itself is not deleted
        self.assertEqual([], obj.occupants)


    # ----------------------------------------------------------------------------------------------------------------

    def test_narrow(self):
        rec_time = 123456.7891
        obj1 = BlockStatus('BX01', BlockAddress(7, 1), Heading.UP, BlockVoltage.FREE_WITH_VOLTAGE, rec_time)
        obj2 = PersistentBlockStatus.narrow(obj1)
        self.assertIsInstance(obj2, PersistentBlockStatus)
        self.assertEqual(obj1, obj2)


    def test_construct_from_db_shift_to_occupied(self):
        voltage_rec_time = 123456.1234
        occupant_rec_time = 123456.7891

        obj = PersistentBlockStatus.construct_from_db(['BX01', '7/1', 'UP', 'FREE_WITH_VOLTAGE', voltage_rec_time],
                                                      ['4660', 'FORWARDS', occupant_rec_time])
        self.assertEqual('BlockStatus:{label:BX01, address:BlockAddress:{detector:7, channel:1}, heading:UP, '
                         'voltage:OCCUPIED_WITH_VOLTAGE{0x1100}, rec_time:123456.123, '
                         'occupants:[PersistentBlockOccupant:{mpu_address:4660, orientation:FORWARDS, '
                         'rec_time:123456.789}]}', str(obj))


    def test_as_db_insert(self):
        address = BlockAddress(7, 1)
        voltage_rec_time = 123456.1234

        obj = PersistentBlockStatus('BX01', address, Heading.UP, BlockVoltage.FREE_WITH_VOLTAGE, voltage_rec_time)
        self.assertEqual(('BX01', '7/1', 'UP', 'FREE_WITH_VOLTAGE', 123456.123), obj.as_db_insert())


    def test_as_db_update(self):
        address = BlockAddress(7, 1)
        voltage_rec_time = 123456.1234

        obj = PersistentBlockStatus('BX01', address, Heading.UP, BlockVoltage.FREE_WITH_VOLTAGE, voltage_rec_time)
        with self.assertRaises(NotImplementedError):
            obj.as_db_update()


    def test_children(self):
        address = BlockAddress(7, 1)
        voltage_rec_time = 123456.1234
        occupant_rec_time = 123456.7891

        obj = PersistentBlockStatus('BX01', address, Heading.UP, BlockVoltage.FREE_WITH_VOLTAGE, voltage_rec_time,
                                    BlockOccupant(4660, Orientation.FORWARDS, occupant_rec_time))
        children = obj.children()
        self.assertEqual(1, len(children))
        self.assertIsInstance(children[0], PersistentBlockOccupant)
        self.assertEqual((4660, 'FORWARDS', 123456.789), children[0].as_db_insert())


    def test_type_name(self):
        self.assertEqual('BlockStatus', PersistentBlockStatus.type_name())


# --------------------------------------------------------------------------------------------------------------------

if __name__ == "__main__":
    unittest.main()
