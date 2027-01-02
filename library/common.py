# Gluon , a terminal-based inventory manager
# Copyright (C) 2022-2025 Simon Alligand | Arma_mainfeer
# contact : simon.alligand@gmail.com

# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.

# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.

# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.

import enum
import typing
import uuid
import warnings
from collections.abc import Callable

Uuid = str


def genUUID(existing: set):
	"""_summary_

	Args:
		existing (set): _description_

	Returns:
		_type_: _description_
	"""
	new_uuid = uuid.uuid4().hex
	while new_uuid in existing:
		new_uuid = uuid.uuid4().hex
	return new_uuid


@warnings.deprecated("Propably unused (replaced with the class Number)")
def isInteger(value: int | float) -> bool:
	if type(value) == int:
		return True
	elif type(value) == float:
		return value.is_integer()
	else:
		return False


########################################################################################
#
# Logging
#
########################################################################################

SOURCE = "UNDEF"
OLD_SOURCE: list[str] = []


def AcquireSource(newSource: str):
	global SOURCE
	OLD_SOURCE.append(SOURCE)
	SOURCE = newSource


def ReleaseSource():
	global SOURCE
	SOURCE = OLD_SOURCE.pop()


def getSource() -> str:
	return SOURCE


def Source(source: str):
	def __wrapper(func: typing.Callable):
		def __wrapped_wrapper(*args, **kwargs):
			AcquireSource(source)
			temp = func(*args, **kwargs)
			ReleaseSource()
			return temp

		return __wrapped_wrapper

	return __wrapper


def log(level, source, text):
	print(f"[{level}]({source}) : {text}")


logger = {
	"INFO": lambda text: log("INFO", SOURCE, text),
	"WARN": lambda text: log("WARN", SOURCE, text),
	"ERROR": lambda text: log("ERROR", SOURCE, text),
	"FATAL": lambda text: log("FATAL", SOURCE, text),
	"DEBUG": lambda text: log("DEBUG", SOURCE, text),
}


def info(text):
	logger["INFO"](text)


def warn(text):
	logger["WARN"](text)


def error(text):
	logger["ERROR"](text)


def fatal(text):
	logger["FATAL"](text)


def debug(text):
	logger["DEBUG"](text)


# def setLogger(
# 	info: None | Callable = None,
# 	warn: None | Callable = None,
# 	error: None | Callable = None,
# 	fatal: None | Callable = None,
# 	debug: None | Callable = None,
# ):
# 	if info is not None:
# 		logger["INFO"] = info
# 	if warn is not None


def setLogger(logger: Callable):
	global log
	log = logger


def setLoggerInfo(infoLogger):
	logger["INFO"] = infoLogger


def setLoggerWarn(warnLogger):
	logger["WARN"] = warnLogger


def setLoggerError(errorLogger):
	logger["ERROR"] = errorLogger


def setLoggerFatal(fatalLogger):
	logger["FATAL"] = fatalLogger


def setLoggerDebug(debugLogger):
	logger["DEBUG"] = debugLogger


def CtrlInfo():
	info("Press CTRL + C to cancel")


LEGAL_COMMAND_AVAILABLE = False


def legalInfo():
	print("Gluon  Copyright (C) 2022-2026  Simon Alligand | Arma_mainfeer")
	print("This program comes with ABSOLUTELY NO WARRANTY", end="")
	if LEGAL_COMMAND_AVAILABLE:
		print(";for details type `show w'.")
	else:
		print(".")
	print("This is free software, and you are welcome to redistribute it")
	if LEGAL_COMMAND_AVAILABLE:
		print("under certain conditions; type `show c' for details.")


########################################################################################
#
# Json related logging
#
########################################################################################


@warnings.deprecated("Will be removed")
@Source("JSON_DECODER")
def jsonErrorSystem(errorMsg, path):
	error(f"in ({path}) at [{errorMsg.lineno},{errorMsg.colno}] : {errorMsg.msg}")


class ERROR(enum.IntEnum):
	MODIFIYING_UNIVERSE = enum.auto() #: Attempted to edit an Universe container
	CREATING_UNIVERSE = enum.auto() #: Attempted to create an Universe in a pre-configured database
	HAS_PARENT = enum.auto() #: Is being moved whitout notice to the parent node
	ALREADY_STORED = enum.auto() #: Is already present in the target node
	NOT_STORED = enum.auto() #: Is absent from the target node
	NOT_A_STORAGE = enum.auto() #: Attempt to store inside a node which isn't a Storage
	NOT_EMPTY = enum.auto() #: Attempted to stack a non empty Storage
	STACKED_STORAGE = enum.auto() #: Somehow stacked a storage
	SAME_OBJECT = enum.auto() #: Attempt to store an object inside of itself
	UNEXPECTED = enum.auto() #: Unexpected error
	DOES_NOT_EXIST = enum.auto() #: Target node doesn't exist
	JSON_DECODER_ERROR = enum.auto() #: Something wrong happend while reading a json file
	VERSION_OUTDATED = enum.auto() #: File format outdated version
	UNKNOWN_VERSION = enum.auto() #: Version number in a file is absent of cannot be read
	MALFORMED_PARENT = enum.auto() #: Model or Object parent property is malformed
	MALFORMED_TYPE = enum.auto() #:Model or Object type property is malformed
	MALFORMED_PROPERTY = enum.auto() #: Model or Object properties property is malformed
	MALFORMED_ALIAS = enum.auto() #: Model category property is malformed
	MALFORMED_ISCATEGORY = enum.auto() #: Model category property is malformed
	MALFORMED_DATABASE = enum.auto() #: Database is unreadable
	UNEXISTANT_FILE = enum.auto() #: Cannot find file
	OVERCONSUMPTION = enum.auto() #: Attempted to set an object count below zero
