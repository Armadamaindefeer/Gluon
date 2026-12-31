import library.cmdUtils.cmdUtils as cutils
from library.common import SOURCE
import sys
from library.cli.app import App
from library.server.server import Server

def main() -> None:	
	#cutils.toggleInternalDebug()
	app = App()

	running = True
	while running:
		try :
			app.CmdHandler.handle_input()
		except KeyboardInterrupt:
			if cutils.Validate("Voulez vous quitter ?",SOURCE,enterIsYes=True): #TEXT
				app.Server.exit(0)

if __name__ == "__main__":
	main()
