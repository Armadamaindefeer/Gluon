from library.server.server import Server
from library.object.universe import Universe
from library.server.default import PATH_DATABASE, PATH_CONFIG
from library.object.factory import make_dict

from flask import Flask
from flask import request
import json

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
def debug_all():
	return {uuid:make_dict(object)[1] for uuid,object in server.Database.objects.items()}

@app.route("/object/<string:id>")
def object_by_id(id):
	if server.Database.exist(id):
		return make_dict(server.Database.objects[id])[1]
	else:
	    return '',404
