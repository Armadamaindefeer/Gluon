from library.datafield.type import *


def validate(value, schema:dict) -> bool:
	field_type= schema["type"]
	python_type = DATAFIELD_TYPE[field_type]

	allowNone = schema.get("allowNone",True)

	if value == None:
		if not allowNone:
			return False
		else:
			return True
	elif type(value) != python_type:
		return False

	if "constraint" in schema:
		constraint = schema["constraint"]
		constraint_func = CONSTRAINT_ALL[constraint['type']]
		constraint_type = constraint["type"]
		constraint_value = schema["constraint"].get("value")

		if constraint_type in CONSTRAINT_UNARY:
			return constraint_func(value) #type: ignore
		elif constraint_type in CONSTRAINT_BINARY:
			return constraint_func(value,constraint_value) #type: ignore
		elif constraint_type in CONSTRAINT_RANGE:
			a,b = constraint_value
			return constraint_func(value,a,b) #type: ignore
		elif constraint_type in CONSTRAINT_SET:
			return constraint_func(value,*constraint_value)

	return True
