"""
Created on 3 Jul 2026

@author: Bruno Beloff (bbeloff@me.com)

A structured representation of a BlockOccupant

{
    "addr": 17767,
    "orientation": "REV"
}
"""

from typing import Self

from mrcs_control.data.persistence import PersistentObject
from mrcs_control.equipment.block.block_persistence import BlockPersistence
from mrcs_core.equipment.block.block_occupant import BlockOccupant
from mrcs_core.navigation.navigation import Orientation


# --------------------------------------------------------------------------------------------------------------------

class PersistentBlockOccupant(BlockOccupant, BlockPersistence, PersistentObject):
    """
    A structured representation of a BlockOccupant
    """


    @classmethod
    def type_name(cls) -> str:
        return BlockOccupant.type_name()  # Persistent classes are for internal use only - advertise the base class


    @classmethod
    def narrow(cls, occupant: BlockOccupant) -> Self:
        return cls(occupant.mpu_address, occupant.orientation, occupant.rec_time)


    @classmethod
    def construct_from_db(cls, row, *child_rows) -> Self:
        mpu_address, orientation, rec_time = row

        return cls(int(mpu_address), Orientation[orientation], rec_time)


    # ----------------------------------------------------------------------------------------------------------------

    def __init__(self, address: int, orientation: Orientation, rec_time: float):
        super().__init__(address, orientation, rec_time)


    # ----------------------------------------------------------------------------------------------------------------

    def save(self) -> None:
        raise NotImplementedError('use BlockStatus class instead')


    # ----------------------------------------------------------------------------------------------------------------

    def as_db_insert(self):
        return self.mpu_address, self.orientation.name, self.rec_time


    def as_db_update(self):
        raise NotImplementedError('only INSERT is supported')
