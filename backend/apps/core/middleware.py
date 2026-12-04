from . import tenant


class TenantContextMiddleware:
    """Garantit qu'aucun contexte d'établissement ne survit à une requête,
    même si un worker de serveur réutilise le même fil d'exécution."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        jeton = tenant.definir_pour_requete(None)
        try:
            return self.get_response(request)
        finally:
            tenant.reinitialiser(jeton)
