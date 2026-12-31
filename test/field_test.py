import unittest
from library.datafield.validator.field import validate
from library.datafield.type import *

class TestFieldValidator(unittest.TestCase):

	def test_invalid_value_type(self):
		test_value = 1 + 2j
		for type in DATAFIELD_TYPE:
			with self.subTest(type=type):
				schema = {"type" : type}
				self.assertFalse(validate(test_value,schema))

	def test_invalid_none_value(self):
		value = None
		self.assertFalse(validate(value,{"type" : "bool","allowNone" : False}))

	def test_valid_none_value(self):
		value = None
		with self.subTest("explicit"):
			self.assertTrue(validate(value,{"type" : "bool","allowNone" : True}))
		with self.subTest("implicit"):
			self.assertTrue(validate(value,{"type" : "bool"}))
