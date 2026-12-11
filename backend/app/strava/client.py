from datetime import datetime, timezone

import requests

from app.strava.errors import StravaError, StravaRateLimited, StravaUnauthorized
from app.strava.models import AuthResult, TokenSet

OAUTH_TOKEN_URL = "https://www.strava.com/oauth/token"


class StravaClient:
    def __init__(self, client_id, client_secret, base_url, timeout=10):
        self._client_id = client_id
        self._client_secret = client_secret
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout
        self._session = requests.Session()

    def exchange_code(self, code) -> AuthResult:
        form = {
            "client_id": self._client_id,
            "client_secret": self._client_secret,
            "code": code,
            "grant_type": "authorization_code",
        }
        data = self._request("POST", OAUTH_TOKEN_URL, data=form)
        tokens = TokenSet(
            access_token=data["access_token"],
            refresh_token=data["refresh_token"],
            expires_at=datetime.fromtimestamp(data["expires_at"], tz=timezone.utc),
        )
        return AuthResult(tokens, data["athlete"]["id"], data["athlete"]["firstname"])

    def refresh(self, refresh_token) -> TokenSet:
        form = {
            "client_id": self._client_id,
            "client_secret": self._client_secret,
            "refresh_token": refresh_token,
            "grant_type": "refresh_token",
        }
        data = self._request("POST", OAUTH_TOKEN_URL, data=form)
        return TokenSet(
            access_token=data["access_token"],
            refresh_token=data["refresh_token"],
            expires_at=datetime.fromtimestamp(data["expires_at"], tz=timezone.utc),
        )

    def list_activities(self, access_token, page, per_page, after=None) -> list[dict]:
        params = {"page": page, "per_page": per_page}
        if after is not None:
            params["after"] = int(after.timestamp())
        return self._request(
            "GET",
            f"{self._base_url}/athlete/activities",
            headers={"Authorization": f"Bearer {access_token}"},
            params=params,
        )

    def _request(self, method, url, **kwargs):
        try:
            response = self._session.request(method, url, timeout=self._timeout, **kwargs)
        except requests.RequestException as exc:
            raise StravaError("Strava unreachable") from exc
        if response.status_code == 401:
            raise StravaUnauthorized()
        if response.status_code == 429:
            raise StravaRateLimited()
        try:
            response.raise_for_status()
            return response.json()
        except requests.RequestException as exc:
            raise StravaError(f"Strava error (HTTP {response.status_code})") from exc
