import threading

_thread_locals = threading.local()

def get_current_db():
    return getattr(_thread_locals, "db", None)

class TenantMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        port = request.get_port()

        if port == "8000":
            _thread_locals.db = "taskmanager_org_a"
        elif port == "7000":
            _thread_locals.db = "taskmanager_org_b"
        elif port == "9000":
            _thread_locals.db = "taskmanager_main"
        else:
            _thread_locals.db = None

        return self.get_response(request)
