import os
import sys


# Optionally add your project path (adjust if needed on PythonAnywhere)
project_home = os.path.dirname(os.path.abspath(__file__))
if project_home not in sys.path:
	sys.path.append(project_home)


# Expose the FastAPI ASGI app as a WSGI-compatible callable for PythonAnywhere
try:
	from main import app as application  # PythonAnywhere can serve ASGI apps directly
except Exception as exc:
	# Provide a simple fallback 500 page if import fails during config
	def application(environ, start_response):
		start_response('500 Internal Server Error', [('Content-Type', 'text/plain')])
		message = f"WSGI failed to load FastAPI app: {exc}\n".encode()
		return [message]


