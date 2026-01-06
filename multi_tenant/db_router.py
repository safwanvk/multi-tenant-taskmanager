class TenantRouter:

    def db_for_read(self, model, **hints):
        request = hints.get("request")
        if request:
            return request.tenant_db

    def db_for_write(self, model, **hints):
        request = hints.get("request")
        if request:
            return request.tenant_db
        return None

    def allow_relation(self, obj1, obj2, **hints):
        if (
            obj1._meta.app_label in ("auth", "contenttypes", "admin", "sessions")
            and obj2._meta.app_label in ("auth", "contenttypes", "admin", "sessions")
        ):
            return True
        return None

    def allow_migrate(self, db, app_label, model_name=None, **hints):
        if app_label in ("auth", "contenttypes", "admin", "sessions"):
            return True
        return None