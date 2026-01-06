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