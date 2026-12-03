"""
Created on 3 Dec 2026

@author: Bruno Beloff (bbeloff@me.com)

Base classes for tests that use the DB.

The DB is put in TEST mode before the first test of the class, and all DB clients are killed after the last.
Subclasses that override setUpClass(..) or tearDownClass(..) must call super().
"""

from mrcs_control.test.test_helper import TestHelper
from mrcs_core.test_support.mrcs_test_case import MRCSAsyncTestCase, MRCSTestCase


# --------------------------------------------------------------------------------------------------------------------

class DbTestCase(MRCSTestCase):
    """
    Base class for synchronous tests that use the DB.
    """

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        TestHelper.dbSetup()


    @classmethod
    def tearDownClass(cls):
        TestHelper.dbTeardown()
        super().tearDownClass()


# --------------------------------------------------------------------------------------------------------------------

class DbAsyncTestCase(MRCSAsyncTestCase):
    """
    Base class for asynchronous tests that use the DB.
    """

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        TestHelper.dbSetup()


    @classmethod
    def tearDownClass(cls):
        TestHelper.dbTeardown()
        super().tearDownClass()
