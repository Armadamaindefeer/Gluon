import base64
import binascii
import numbers

from flask import Flask, request

from library.model.factory import ModelToDict
from library.model.type import FilledModel
from library.object.factory import make_dict as ObjectToDict
from library.object.validator import validate as PropertyValidator
from library.server.default import PATH_CONFIG, PATH_DATABASE
from library.server.server import DatabaseManager
from library.version import Version

app = Flask("GluonServer")

server = DatabaseManager()
server.start()

@app.route("/")
def hello_world():
	return [str(url) for url in app.url_map.iter_rules()]

@app.route("/debug/reload/database")
def reload_database():
    server.loadDatabase(PATH_DATABASE)
    return "reloaded"

@app.route("/debug/reload/config")
def reload_config():
    server.loadConfig(PATH_CONFIG)
    return "reloaded"

@app.route("/debug/reload/model")
def reload_models():
	Model_library_path = server.Config["ModelLibraryPath"]
	server.loadModels(Model_library_path)
	return "reloaded"

@app.route("/debug/universe")
def debug_universe():
	return {uuid:ObjectToDict(object)[1] for uuid,object in server.Database.objects.items()}

@app.route("/debug/library")
def debug_library():
	out = {}
	for path, model in server.Model_library.items():
		out[path] = ModelToDict(model).copy()
		out[path]["base64"] = base64.urlsafe_b64encode(path.encode("ascii")).decode("ascii")
		
	return out

@app.route("/object", methods=["POST"])
def object_new():
	result = request.json
	if type(result) != dict:
		return '',400
	expected = {"model" : str , "count" : numbers.Number , "properties" : dict , "parent" : str}
	for key, key_type in expected.items():
		if key not in result:
			return {"msg" : f"Missing key '{key}'"},400
		if not isinstance(result[key],key_type):
			return {"msg" : f"Invalid type for key '{key}' (got {type(result[key]) }expected : '{key_type}')"},400

	if not server.Database.exist(result["parent"]):
		return {"msg" : f"UUID {result["parent"]} not found"},400

	if result["count"] <= 0 :
		return {"msg" : f"Count must be superior to zero (got {result["count"]})"}

	# Model validation
	if result["model"] not in server.Model_library:
		return {"msg" : f"Unknown model '{result["model"]}'"},400

	model_object = server.Model_library[result["model"]]
	if (res_code := PropertyValidator(result["properties"],model_object)) != 0:
		return {"msg" :  "Invalid or illformed properties" , "res_code" : res_code},400

	filled = FilledModel()
	filled.properties = result["properties"]
	filled.model = model_object

	return '',500


@app.route("/object/<string:id>", methods=["GET", "DELETE"])
def object_by_id(id):
	if not server.Database.exist(id):
		return '',404
	if request.method == "GET":
		return ObjectToDict(server.Database.objects[id])[1]
	elif request.method == "DELETE":
		deleteChildren =  bool(request.args.get("deleteChildren"))
		res_code = server.Database.destroy(id,deleteChildren)			
		return {"error":res_code},200
	else:
		return "",405

@app.route("/model/<string:id_base64>")
def model_by_id(id_base64):
	try:
		id = base64.urlsafe_b64decode(id_base64)
		id = id.decode("ascii")
		if (value := server.Model_library.get(id)) is not None:
			return ModelToDict(value)
		else:
			return {},404
	except binascii.Error as e:
		return {"msg" : e.args},400
