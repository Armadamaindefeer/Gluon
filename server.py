from library.server.server import Server
from library.object.universe import Universe
from library.server.default import PATH_DATABASE, PATH_CONFIG
from library.object.factory import make_dict as ObjectToDict
from library.model.factory import ModelToDict
from library.object.validator import validate as PropertyValidator
from library.model.type import FilledModel

from flask import Flask
from flask import request
import json
import base64
import numbers

app = Flask("GluonServer")

server = Server()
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
	out = dict()
	for path, model in server.Model_library.items():
		out[path] = ModelToDict(model)
		out[path]["base64"] = base64.urlsafe_b64encode(path.encode("ascii")).decode("ascii")
		
	return {path:ModelToDict(model) for path, model in server.Model_library.items()}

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
	if result["model"] not in server.Model_library.keys():
		return {"msg" : f"Unknown model '{result["model"]}'"},400

	model_object = server.Model_library[result["model"]]
	if (res_code := PropertyValidator(result["properties"],model_object)) != 0:
		return {"msg" :  f"Invalid or illformed properties"},400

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
		deleteChildren =  True if request.args.get("deleteChildren") else False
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
	except:
		return {},400
