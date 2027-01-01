from library.datafield.validator.field import validate as datafieldValidator
from library.model.type import Model
from library.object.type import Generic
from library.common import ERROR

def validate(properties : dict, model : Model) -> int:
	for property,value in properties.items():
		if property not in model.properties.keys():
			return ERROR.MALFORMED_PROPERTY
		if not datafieldValidator(value,model.properties[property]):
			return ERROR.MALFORMED_PROPERTY
	return 0
