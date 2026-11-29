"""Ciclo de vida didático: login único, renovação sob demanda, falha fechada."""
import time
from urllib.error import HTTPError

class SessionDenied(Exception):
    pass

class AppRoleProvider:
    def __init__(self, request, role_id, secret_id, clock=time.monotonic):
        self.request, self.clock = request, clock
        self.bootstrap = (role_id, secret_id)
        self.token = None
        self.expires = self.renew_at = 0
        self.renewable = False
        self.blocked = False

    def _accept(self, response, started):
        auth = response["auth"]
        token = auth["client_token"]
        ttl = auth["lease_duration"]
        if not isinstance(token, str) or not token or type(ttl) is not int or ttl <= 0:
            raise ValueError("Resposta de autenticação inválida")
        self.token = token
        self.expires = started + ttl
        self.renew_at = started + ttl * 0.6
        self.renewable = auth.get("renewable") is True
        if self.clock() >= self.expires:
            raise SessionDenied()

    def _invalidate(self):
        self.token = None
        self.bootstrap = None
        self.blocked = True

    def read(self):
        if self.blocked:
            raise SessionDenied()
        try:
            if self.bootstrap is not None:
                role, secret = self.bootstrap
                self.bootstrap = None
                started = self.clock()
                response = self.request("/v1/auth/approle/login",
                                        payload={"role_id": role, "secret_id": secret})
                self._accept(response, started)
            elif self.clock() >= self.expires:
                raise SessionDenied()
            elif self.renewable and self.clock() >= self.renew_at:
                started = self.clock()
                self._accept(self.request("/v1/auth/token/renew-self", token=self.token,
                                          payload={}), started)
            data = self.request("/v1/secret/data/agenteia-lab/fctia", token=self.token)
            value = data["data"]["data"]["api_key"]
            if not isinstance(value, str):
                raise ValueError("Tipo inválido")
            return value
        except HTTPError:
            # Qualquer falha de login/renovação/leitura encerra a sessão didática.
            self._invalidate()
            raise
        except Exception:
            self._invalidate()
            raise
