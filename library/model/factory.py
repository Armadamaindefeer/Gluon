from library.model.type import Model


def ModelToDict(model : Model) -> dict:
	return model.__dict__
