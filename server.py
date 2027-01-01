import base64
import binascii
import numbers

from flask import Flask, request

from library.model.factory import ModelToDict
from library.model.type import FilledModel
from library.object.factory import make_dict as ObjectToDict
from library.object.type import Storage
from library.object.validator import validate as PropertyValidator
from library.server.default import PATH_CONFIG, PATH_DATABASE
from library.server.server import DatabaseManager
from library.version import Version

app = Flask("GluonServer")

server = DatabaseManager()

server.start()


def HtmlError(type: int):
	def return_code(message="An Error occured (check code)", code=0) -> tuple[dict, int]:
		return {"msg": message, "code": code}, type

	return return_code


def HtmlSuccess(msg="Operation sucessful"):
	return {"msg": msg, "code": 0}, 200


class HTML_ERROR:
	BadRequest = HtmlError(400)
	Unauthorized = HtmlError(401)
	Forbidden = HtmlError(403)
	NotFound = HtmlError(404)
	MethodNotAllowed = HtmlError(405)
	TooManyRequests = HtmlError(429)
	InternalError = HtmlError(500)
	NotImplemented = HtmlError(501)


@app.route("/")
def hello_world():
	return {
		"Version": Version.modules,
		"endpoint": [str(url) for url in app.url_map.iter_rules()],
	}


@app.route("/debug/reload/database")
def reload_database():
	if (res := server.loadDatabase(PATH_DATABASE)) != 0:
		return HTML_ERROR.InternalError(code=res)
	else:
		return HtmlSuccess()


@app.route("/debug/reload/config")
def reload_config():
	if (res := server.loadConfig(PATH_CONFIG)) != 0:
		return HTML_ERROR.InternalError(code=res)
	else:
		return HtmlSuccess()


@app.route("/debug/reload/model")
def reload_models():
	Model_library_path = server.Config["ModelLibraryPath"]
	if (res := server.loadModels(Model_library_path)) != 0:
		return HTML_ERROR.InternalError(code=res)
	else:
		return HtmlSuccess()


@app.route("/debug/universe")
def debug_universe():
	return {
		uuid: ObjectToDict(object)[1]
		for uuid, object in server.Database.objects.items()
	}


@app.route("/debug/library")
def debug_library():
	out = {}
	for path, model in server.Model_library.items():
		out[path] = ModelToDict(model).copy()
		out[path]["base64"] = base64.urlsafe_b64encode(path.encode("ascii")).decode(
			"ascii"
		)

	return out


@app.route("/object", methods=["POST"])
def object_new():
	result = request.json
	if type(result) != dict:
		return HTML_ERROR.BadRequest("Request should be dict-like")
	expected = {
		"model": str,
		"count": numbers.Number,
		"properties": dict,
		"parent": str,
	}
	for key, key_type in expected.items():
		if key not in result:
			return HTML_ERROR.BadRequest(f"Missing key '{key}'")
		if not isinstance(result[key], key_type):
			return HTML_ERROR.BadRequest(
				f"Invalid type for key '{key}' (got {type(result[key])}expected : '{key_type}')"
			)

	if not server.Database.exist(result["parent"]):
		return HTML_ERROR.NotFound(f"UUID '{result['parent']}' not found")

	if server.Database.objects[result["parent"]].type != Storage.type:
		return HTML_ERROR.BadRequest(f"Target UUID '{result['parent']}' not a storage")

	if result["count"] <= 0:
		return HTML_ERROR.BadRequest(
			f"Count must be superior to zero (got {result['count']})"
		)

	# Model validation
	if result["model"] not in server.Model_library:
		return HTML_ERROR.NotFound(f"Unknown model '{result['model']}'")

	model_object = server.Model_library[result["model"]]
	if (res_code := PropertyValidator(result["properties"], model_object)) != 0:
		return HTML_ERROR.BadRequest("Invalid or illformed properties", code=res_code)

	filled = FilledModel()
	filled.properties = result["properties"]
	filled.model = model_object

	uuid = server.Database.create(filled,result["parent"])

	return HtmlSuccess(uuid)

@app.route("/object/<string:id>", methods=["GET", "DELETE"])
def object_by_id(id):
	if not server.Database.exist(id):
		return HTML_ERROR.NotFound()
	if request.method == "GET":
		return ObjectToDict(server.Database.objects[id])[1]
	elif request.method == "DELETE":
		deleteChildren = bool(request.args.get("deleteChildren"))
		if (res_code := server.Database.destroy(id, deleteChildren)) != 0:
			return HTML_ERROR.BadRequest(code=res_code)
		return HtmlSuccess()
	else:
		return HTML_ERROR.MethodNotAllowed()


@app.route("/model/<string:id_base64>")
def model_by_id(id_base64):
	try:
		id = base64.urlsafe_b64decode(id_base64)
		id = id.decode("ascii")
		if (value := server.Model_library.get(id)) is not None:
			return ModelToDict(value)
		else:
			return HTML_ERROR.NotFound()
	except (binascii.Error, UnicodeDecodeError) as e:
		return HTML_ERROR.BadRequest(str(e))
#aGFzTmFtZQ==
