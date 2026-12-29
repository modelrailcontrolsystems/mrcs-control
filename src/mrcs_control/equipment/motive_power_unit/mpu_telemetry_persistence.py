"""
Created on 7 Dec 2026

@author: Bruno Beloff (bbeloff@me.com)

SQLite database management for MPUTelemetry
"""

from abc import ABC
from typing import Self

from mrcs_control.data.persistence import PersistentObject
from mrcs_control.db.db_client import DbClient
from mrcs_control.db.db_name import DbName


# --------------------------------------------------------------------------------------------------------------------

class MPUTelemetryPersistence(PersistentObject, ABC):
    """
    SQLite database management for MPUTelemetry
    """

    __DB_NAME = DbName.Telemetry

    __TABLE_NAME = 'mpu_telemetry'
    __TABLE_VERSION = 1


    @classmethod
    def db_name(cls) -> DbName:
        return cls.__DB_NAME


    @classmethod
    def table(cls):
        return f'{cls.__TABLE_NAME}_v{cls.__TABLE_VERSION}'


    # ----------------------------------------------------------------------------------------------------------------

    @classmethod
    def _create_tables(cls, client: DbClient):
        table = cls.table()
        sql = f'''
            CREATE TABLE IF NOT EXISTS {table} (
            mpu_label TEXT PRIMARY KEY, 
            block_label TEXT, 
            block_offset FLOAT, 
            world_kph_speed FLOAT,
            heading TEXT)
            '''
        client.execute(sql)

        sql = f'CREATE INDEX IF NOT EXISTS {table}_mpu_label ON {table}(mpu_label)'
        client.execute(sql)


    @classmethod
    def _drop_tables(cls, client):
        table = cls.table()
        sql = f'DROP INDEX IF EXISTS {table}_mpu_label'
        client.execute(sql)

        sql = f'DROP TABLE IF EXISTS {table}'
        client.execute(sql)


    # ----------------------------------------------------------------------------------------------------------------

    @classmethod
    def find_all(cls) -> list[Self]:
        client = DbClient.instance(cls.db_name())

        table = cls.table()
        sql = f'SELECT mpu_label, block_label, block_offset, world_kph_speed, heading FROM {table} ORDER BY mpu_label'
        client.execute(sql)
        rows = client.fetchall()

        return [cls.construct_from_db(row) for row in rows]


    @classmethod
    def find(cls, mpu_label: str) -> Self | None:
        client = DbClient.instance(cls.db_name())

        table = cls.table()
        sql = f'SELECT mpu_label, block_label, block_offset, world_kph_speed, heading FROM {table} WHERE mpu_label = ?'
        client.execute(sql, data=(mpu_label,))
        row = client.fetchone()

        if not row:
            return None

        return cls.construct_from_db(row)


    # ----------------------------------------------------------------------------------------------------------------

    @classmethod
    def insert(cls, telemetry: PersistentObject) -> None:
        client = DbClient.instance(cls.db_name())

        try:
            client.txIMMEDIATE()

            table = cls.table()
            sql = (
                f'REPLACE INTO {table} (mpu_label, block_label, block_offset, world_kph_speed, heading) '
                f'VALUES (?, ?, ?, ?, ?)')
            client.execute(sql, data=telemetry.as_db_insert())

            client.txCOMMIT()

        except Exception as exc:
            client.txROLLBACK(exc)
            raise


    @classmethod
    def zero_speeds(cls) -> None:
        client = DbClient.instance(cls.db_name())

        try:
            client.txIMMEDIATE()

            table = cls.table()
            # noinspection SqlWithoutWhere
            sql = f'UPDATE {table} SET world_kph_speed = 0.0'
            client.execute(sql)

            client.txCOMMIT()

        except Exception as exc:
            client.txROLLBACK(exc)
            raise


    @classmethod
    def delete(cls, mpu_label: str) -> None:
        client = DbClient.instance(cls.db_name())

        try:
            client.txIMMEDIATE()

            table = cls.table()
            sql = f'DELETE FROM {table} WHERE mpu_label = ?'
            client.execute(sql, data=(mpu_label,))

            client.txCOMMIT()

        except Exception as exc:
            client.txROLLBACK(exc)
            raise
