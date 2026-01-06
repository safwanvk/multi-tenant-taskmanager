class TenantMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        port = request.get_port()

        if port == "8000":
            request.tenant_db = "taskmanager_org_a"
            request.organization = "ORG_A"
        elif port == "7000":
            request.tenant_db = "taskmanager_org_b"
            request.organization = "ORG_B"
        elif port == "9000":
            request.tenant_db = "taskmanager_main"
            request.organization = "MAIN"
        else:
            raise Exception("Invalid tenant access")

        return self.get_response(request)

class CurrentUserMiddleware:
    """
    Attaches current user and IP address to model instances for audit logging.
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Attach to request
        response = self.get_response(request)
        return response

    def process_view(self, request, view_func, view_args, view_kwargs):
        # Store current user and IP in thread-local
        if hasattr(request, 'user'):
            request._current_user = request.user
            request._ip_address = self.get_client_ip(request)

        return None

    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            return x_forwarded_for.split(',')[0]
        return request.META.get('REMOTE_ADDR')
