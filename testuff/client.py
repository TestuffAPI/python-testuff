"""
The client of the Testuff API.

All the requests and the responses of the API use JSON.
"""

from dataclasses import is_dataclass, asdict
import requests
from requests.auth import HTTPBasicAuth

from .models import BaseModel, Run, LabSummary

API = "api/v0"

# the fields that are sent to the server as a list of names and not as a list
# of objects
_NAMES_FIELDS = ("labels",)


class TestuffClient:
    __test__ = False

    def __init__(self, email, password, base_url="https://service2.testuff.com", timeout=30):
        self.auth = HTTPBasicAuth(email, password)
        self.base_url = base_url.rstrip("/")
        self.login = email
        self.password = password
        self.timeout = timeout
        self.headers = {
            "Accept": "application/json",
            "Content-Type": "application/json",
        }

    #  Public methods
    def get_token(self):
        """Returns the automation token of the user."""
        endpoint = "login"
        url = f"{self.base_url}/{API}/{endpoint}/"
        params = {"login": self.login, "password": self.password}
        response = requests.post(url, headers=self.headers, json=params, timeout=self.timeout)
        response.raise_for_status()
        data = response.json()
        return data.get("token")

    def get_by_id(self, model_cls, id):
        """Returns a single object of the given type."""
        endpoint = model_cls.API_ENDPOINT
        url = f"{self.base_url}/{API}/{endpoint}/{id}/"
        response = requests.get(url, headers=self.headers, auth=self.auth, timeout=self.timeout)
        if response.status_code == 404:
            return None
        response.raise_for_status()
        obj = response.json()
        if isinstance(obj, dict):
            return model_cls.from_dict(obj)
        return None

    def get(self, model_cls, **params):
        """Returns the objects of the given type that match the given filters."""
        endpoint = model_cls.API_ENDPOINT
        url = f"{self.base_url}/{API}/{endpoint}/"
        attrs = {}
        if params:
            attrs = {k: v for k, v in params.items() if k in getattr(model_cls, "ALLOWED_PARAMS", [])}
        while url:
            response = requests.get(url, headers=self.headers, auth=self.auth, params=attrs, timeout=self.timeout)
            response.raise_for_status()
            response_data = response.json()
            if isinstance(response_data, dict) and "meta" in response_data and "objects" in response_data:
                for obj in response_data["objects"]:
                    yield model_cls.from_dict(obj)
                attrs = None
                next = response_data["meta"].get("next")
                if next:
                    url = f"{self.base_url}{next}"
                else:
                    url = None
                    break
            else:
                url = None
                break

    def add(self, model_cls, **params):
        """Creates a new object of the given type."""
        if model_cls is None:
            return None
        endpoint = model_cls.API_ENDPOINT
        url = f"{self.base_url}/{API}/{endpoint}/"
        response = requests.post(url, headers=self.headers, auth=self.auth,
                                 json=self._to_api_params(model_cls, params), timeout=self.timeout)
        response.raise_for_status()
        return model_cls.from_dict(response.json())

    def add_automation(self, token, **params):
        """Reports the result of a test that was executed by an automation tool."""
        endpoint = "testone"
        url = f"{self.base_url}/{API}/{endpoint}/?token={token}"
        # check post params:
        POST_FIELDS_REQUIRED = ['branch_id', 'name', 'status']
        POST_FIELDS_OPTIONAL = ['lab_name', 'seconds', 'comment', 'automation_id']
        fields = POST_FIELDS_REQUIRED + POST_FIELDS_OPTIONAL

        attrs = {}
        if params:
            attrs = {k: v for k, v in params.items() if k in fields}

        for field in POST_FIELDS_REQUIRED:
            if field not in params:
                print(f"Missing field: {field}")
                print(f"\nThese fields are required:")
                print(f"{', '.join(POST_FIELDS_REQUIRED)}")
                print(f"\nThese fields are optional:")
                print(f"{', '.join(POST_FIELDS_OPTIONAL)}")
                return None

        response = requests.post(url, headers=self.headers, json=attrs, timeout=self.timeout)
        response.raise_for_status()
        return Run.from_dict(response.json())

    def save(self, model_cls, id, **params):
        """Updates an existing object of the given type."""
        if model_cls is None:
            return None
        endpoint = model_cls.API_ENDPOINT
        url = f"{self.base_url}/{API}/{endpoint}/{id}/"
        response = requests.put(url, headers=self.headers, auth=self.auth,
                                json=self._to_api_params(model_cls, params), timeout=self.timeout)
        response.raise_for_status()
        return model_cls.from_dict(response.json())

    def delete(self, model_cls, id):
        """Deletes an existing object of the given type."""
        if model_cls is None:
            return None
        endpoint = model_cls.API_ENDPOINT
        url = f"{self.base_url}/{API}/{endpoint}/{id}/"
        response = requests.delete(url, headers=self.headers, auth=self.auth, timeout=self.timeout)
        response.raise_for_status()
        return response.status_code == 204

    def get_lab_summary(self, lab_id):
        """Returns the summary of a lab - the statistics of its testers."""
        url = f"{self.base_url}/{API}/lab_summary/{lab_id}/"
        response = requests.get(url, headers=self.headers, auth=self.auth, timeout=self.timeout)
        if response.status_code == 404:
            return None
        response.raise_for_status()
        return LabSummary.from_dict(response.json())

    #  Private methods
    def _to_api_params(self, model_cls, params):
        """
        Converts the parameters to the format that is expected by the API:
        the names of the fields are the names of the fields of the API and the
        objects are converted to their JSON representation.
        """
        attrs = {}
        for name, value in params.items():
            if value is None:
                continue
            api_name = model_cls.api_field_name(name) if model_cls else name
            if name in _NAMES_FIELDS:
                value = [self._to_name(item) for item in value]
            else:
                value = self._to_json(value)
            attrs[api_name] = value
        return attrs

    def _to_name(self, item):
        """The name of a label."""
        if isinstance(item, str):
            return item
        if isinstance(item, dict):
            return item.get("name")
        return getattr(item, "name", None)

    def _to_json(self, value):
        """Converts an object to a value that can be sent as JSON."""
        if isinstance(value, BaseModel):
            # the names of the fields of the API may be different from the names
            # of the fields of the model
            return {value.api_field_name(name): self._to_json(item)
                    for name, item in asdict(value).items() if item is not None}
        if is_dataclass(value) and not isinstance(value, type):
            return asdict(value)
        if isinstance(value, list):
            return [self._to_json(item) for item in value]
        if isinstance(value, dict):
            return {k: self._to_json(v) for k, v in value.items()}
        return value
