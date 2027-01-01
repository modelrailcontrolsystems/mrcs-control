"""
Created on 3 Jul 2026

@author: Bruno Beloff (bbeloff@me.com)

A structured representation of a BlockStatus

{
    "type": "BlockStatus",
    "label": "N01",
    "heading": "UP",
    "voltage": "OCCUPIED_WITH_VOLTAGE",
    "occupants": [
        {
            "addr": 4660,
            "orientation": "FORWARDS"
        },
        {
            "addr": 17767,
            "orientation": "BACKWARDS"
        }
    ]
}
"""

from collections.abc import Sequence
from typing import Self

from mrcs_control.data.persistence import PersistentObject
from mrcs_control.equipment.block.block_persistence import BlockPersistence
from mrcs_control.equipment.block.persistent_block_occupant import PersistentBlockOccupant
from mrcs_control.equipment.turnout.persistent_turnout_status import PersistentTurnoutStatus
from mrcs_core.equipment.block.block_address import BlockAddress
from mrcs_core.equipment.block.block_enums import BlockVoltage
from mrcs_core.equipment.block.block_occupant import BlockOccupant
from mrcs_core.equipment.block.block_status import BlockStatus
from mrcs_core.equipment.turnout.turnout_status import TurnoutStatus
from mrcs_core.navigation.navigation import Heading


# --------------------------------------------------------------------------------------------------------------------

class PersistentBlockStatus(BlockStatus, BlockPersistence, PersistentObject):
    """
    a structured representation of a BlockStatus
    """


    @classmethod
    def type_name(cls) -> str:
        return BlockStatus.type_name()  # Persistent classes are for internal use only - advertise the base class


    @classmethod
    def narrow(cls, block: BlockStatus) -> Self:
        return cls(block.label, block.address, block.heading, block.voltage, block.rec_time)


    @classmethod
    def construct_from_db(cls, row, *child_rows) -> Self:
        label, shortform_address, db_heading, db_voltage, rec_time = row

        address = BlockAddress.construct_from_shortform(shortform_address)
        heading = Heading[db_heading]
        voltage = BlockVoltage[db_voltage]

        occupants = [PersistentBlockOccupant.construct_from_db(occupant_row) for occupant_row in child_rows]

        if occupants and voltage == BlockVoltage.FREE_WITH_VOLTAGE:
            voltage = BlockVoltage.OCCUPIED_WITH_VOLTAGE  # correct for out-of-sync data collection

        return cls(label, address, heading, voltage, rec_time, *occupants)


    # ----------------------------------------------------------------------------------------------------------------

    def __init__(self, label: str, address: BlockAddress, heading: Heading, voltage: BlockVoltage, rec_time: float,
                 *occupants: BlockOccupant):
        super().__init__(label, address, heading, voltage, rec_time, *occupants)


    # ----------------------------------------------------------------------------------------------------------------

    def save(self) -> None:
        type(self).insert(self)


    # ----------------------------------------------------------------------------------------------------------------

    @property
    def turnouts(self) -> list[TurnoutStatus]:
        return PersistentTurnoutStatus.find_for_block(self.label)


    # ----------------------------------------------------------------------------------------------------------------

    def as_db_insert(self):
        return self.label, self.address.shortform, self.heading.name, self.voltage.name, self.rec_time


    def as_db_update(self):
        raise NotImplementedError('use BlockReport classes instead')


    def children(self) -> Sequence[PersistentObject]:
        return [PersistentBlockOccupant.narrow(occupant) for occupant in self.occupants]
