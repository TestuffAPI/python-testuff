"""
Models of the Testuff API.

The names of the fields are the names of the fields of the API (as they are
documented in the API help page), so the models can be used to send and to
receive data without any conversion.
"""

from dataclasses import dataclass, MISSING
from typing import Optional, List, Dict, Union, Any, get_origin, get_args


class BaseModel:
    """
    Base class of all the models of the API.

    ALLOWED_PARAMS - the query parameters that are accepted by the endpoint of
                     the model (they are used to filter the results)
    FIELDS_READ_ONLY - the fields that are calculated by the server and cannot
                       be set
    _field_mapping - the mapping between the name of the field of the model
                     and the name of the field in the API
    """

    ALLOWED_PARAMS: List[str] = []
    FIELDS_READ_ONLY: List[str] = []
    _field_mapping: Dict[str, str] = {}

    @classmethod
    def api_field_name(cls, name: str) -> str:
        """The name of the field in the API."""
        return cls._field_mapping.get(name, name)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]):
        """
        Creates the object from a dictionary that was received from the API.
        """
        if not isinstance(data, dict):
            return cls()
        field_values = {}
        for name, field_type in cls.__annotations__.items():
            json_key = cls.api_field_name(name)
            if json_key not in data:
                # the field was not sent by the server, keep its default value
                field_values[name] = cls._default_value(name)
                continue
            value = data.get(json_key)

            origin = get_origin(field_type)
            args = get_args(field_type)

            if origin is Union and type(None) in args:
                # the field is optional
                non_none_args = [arg for arg in args if arg is not type(None)]
                if len(non_none_args) == 1:
                    value = cls._convert_value(non_none_args[0], value)
            else:
                value = cls._convert_value(field_type, value)

            field_values[name] = value
        return cls(**field_values)

    @classmethod
    def _default_value(cls, name):
        """The default value of the field."""
        field = getattr(cls, "__dataclass_fields__", {}).get(name)
        if field is None:
            return None
        if field.default is not MISSING:
            return field.default
        if field.default_factory is not MISSING:
            return field.default_factory()
        return None

    @classmethod
    def _convert_value(cls, field_type, value):
        """Converts a value that was received from the API to its python type."""
        origin = get_origin(field_type)
        args = get_args(field_type)

        if origin in (list, List):
            if not isinstance(value, list):
                return value
            item_type = args[0] if args else None
            if item_type is None or item_type is dict:
                return value
            if hasattr(item_type, "from_dict"):
                return [item_type.from_dict(item) for item in value]
            return value

        if hasattr(field_type, "from_dict") and value is not None:
            return field_type.from_dict(value)

        return value

    @classmethod
    def print_help(cls):
        print(f"{cls.__name__}")
        print(f"\nValid fields for Query:")
        print(f"{', '.join(cls.ALLOWED_PARAMS)}")
        print(f"\nValid fields for initialization:")
        for name, annotation in cls.__annotations__.items():
            origin = get_origin(annotation)
            args = get_args(annotation)
            required = True
            if origin is Union and type(None) in args:
                required = False
                inner_types = [arg for arg in args if arg is not type(None)]
                if len(inner_types) == 1:
                    typ = inner_types[0]
                else:
                    typ = inner_types
            else:
                typ = annotation

            # Get readable type name if possible
            if hasattr(typ, "__name__"):
                type_str = typ.__name__
            else:
                type_str = str(typ).replace("typing.", "")

            if name not in getattr(cls, "FIELDS_READ_ONLY", []):
                print(f"  {name} ({'required' if required else 'optional'}) : {type_str}")


@dataclass
class Attachment(BaseModel):
    """A file that is attached to a test, a task, a defect or a requirement."""
    id: Optional[str] = None
    filename: Optional[str] = None
    name: Optional[str] = None
    url: Optional[str] = None
    mime_type: Optional[str] = None
    step: Optional[int] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]):
        obj = super().from_dict(data)
        # the API documents the name of the file as "name", the server sends it
        # as "filename"
        if not obj.name:
            obj.name = obj.filename
        return obj


@dataclass
class Label(BaseModel):
    """A label of a project."""
    id: Optional[str] = None
    name: Optional[str] = None


@dataclass
class Step(BaseModel):
    """A step of a test or of a task."""
    id: Optional[str] = None
    description: Optional[str] = None
    expected: Optional[str] = None
    position: Optional[int] = None
    test_id: Optional[str] = None


@dataclass
class Tester(BaseModel):
    """The statistics of a tester in the summary of a lab."""
    id: Optional[str] = None
    name: Optional[str] = None
    passed: Optional[float] = None
    failed: Optional[float] = None
    blocked: Optional[float] = None
    not_run: Optional[float] = None
    defects: Optional[float] = None
    actual: Optional[float] = None
    comments: Optional[float] = None
    days: Optional[float] = None
    prediction: Optional[float] = None


@dataclass
class Test(BaseModel):
    """A test of a suite."""
    # Mandatory: no default
    suite_id: str
    summary: str
    # Optional: with default
    id: Optional[str] = None
    preconditions: Optional[str] = None
    steps: Optional[List[Step]] = None
    automation_id: Optional[str] = None
    dependent_on_test_id: Optional[str] = None
    estimated_time: Optional[str] = None
    actual_time: Optional[str] = None
    priority: Optional[int] = 2
    softlink_of_test_id: Optional[str] = None
    status: Optional[str] = None
    test_category: Optional[str] = None
    labels: Optional[List[Label]] = None
    attachments: Optional[List[Attachment]] = None
    custom_fields: Optional[Dict[str, Any]] = None
    rtl: Optional[bool] = None
    # ReadOnly: with defaults
    suite_name: Optional[str] = None
    branch_id: Optional[str] = None
    project_id: Optional[str] = None
    comments: Optional[int] = 0
    last_run_status: Optional[str] = None
    last_run_date: Optional[str] = None
    last_actual_time: Optional[str] = None
    last_run_user_id: Optional[str] = None
    last_run_user_name: Optional[str] = None
    numbering: Optional[int] = None
    position_in_suite: Optional[int] = None
    create_date: Optional[str] = None
    create_user_id: Optional[str] = None
    create_user_name: Optional[str] = None
    update_date: Optional[str] = None
    update_user_id: Optional[str] = None
    update_user_name: Optional[str] = None
    resource_uri: Optional[str] = None

    API_ENDPOINT = "test"
    _field_mapping = {
        "custom_fields": "customFields",
    }
    FIELDS_READ_ONLY = [
        "suite_name", "branch_id", "project_id", "comments", "last_run_status", "last_run_date",
        "last_actual_time", "last_run_user_id", "last_run_user_name", "numbering",
        "position_in_suite", "create_date", "create_user_id", "create_user_name", "update_date",
        "update_user_id", "update_user_name", "resource_uri",
    ]
    ALLOWED_PARAMS = [
        "id", "suite", "branch", "req", "lab", "automation_id", "summary", "summary_contains",
        "test_category", "test_category_contains", "priority", "last_run_status", "labels_name",
        "create_date_gt", "update_date_gt", "update_user_id", "create_user_id",
    ]


@dataclass
class Run(BaseModel):
    """A task - the execution of a test."""
    # Mandatory: no default
    test_id: str
    user_id: str
    status: str
    # Optional: with default
    id: Optional[str] = None
    seconds: Optional[int] = None
    lab_id: Optional[str] = None
    lab_name: Optional[str] = None
    conf_name: Optional[str] = None
    split_configurations: Optional[bool] = None
    steps_failed: Optional[str] = None
    steps_passed: Optional[str] = None
    steps_wontdo: Optional[str] = None
    steps_blocked: Optional[str] = None
    product_version: Optional[str] = None
    priority: Optional[int] = 2
    due_days: Optional[int] = None
    comment: Optional[str] = None
    due_date: Optional[str] = None
    labels: Optional[List[Label]] = None
    # ReadOnly: with defaults
    summary: Optional[str] = None
    preconditions: Optional[str] = None
    suite_name: Optional[str] = None
    test_category: Optional[str] = None
    estimated_time: Optional[str] = None
    actual_time: Optional[str] = None
    attachments: Optional[List[Attachment]] = None
    steps: Optional[List[Step]] = None
    custom_fields: Optional[Dict[str, Any]] = None
    automation: Optional[bool] = None
    automation_id: Optional[str] = None
    branch_id: Optional[str] = None
    project_id: Optional[str] = None
    comments: Optional[int] = 0
    create_date: Optional[str] = None
    dependent_on_test_id: Optional[str] = None
    lab: Optional[Dict[str, Any]] = None
    position: Optional[int] = None
    position_in_lab: Optional[int] = None
    position_in_suite: Optional[int] = None
    resource_uri: Optional[str] = None
    rtl: Optional[bool] = None
    run_date: Optional[str] = None
    user: Optional[str] = None
    user_name: Optional[str] = None

    API_ENDPOINT = "run"
    _field_mapping = {
        "custom_fields": "customFields",
    }
    FIELDS_READ_ONLY = [
        "summary", "preconditions", "suite_name", "test_category", "estimated_time", "actual_time",
        "attachments", "steps", "automation", "automation_id", "branch_id", "project_id", "comments",
        "create_date", "dependent_on_test_id", "lab", "position", "position_in_lab",
        "position_in_suite", "resource_uri", "rtl", "run_date", "user", "user_name",
    ]
    ALLOWED_PARAMS = [
        "id", "branch", "lab", "test", "lab_name", "lab_name_contains", "labels_name",
        "comments_gte", "create_date", "create_date_gte", "create_date_lte", "run_date_gte",
        "run_date_lte", "due_date_gt",
    ]


@dataclass
class Defect(BaseModel):
    """A defect that was reported."""
    # Mandatory: no default
    summary: str
    # Optional: with default
    id: Optional[str] = None
    description: Optional[str] = None
    branch_id: Optional[str] = None
    user_id: Optional[str] = None
    run_id: Optional[str] = None
    run_step_position: Optional[int] = 0
    bug_tracker_url: Optional[str] = None
    status: Optional[str] = None
    severity: Optional[str] = None
    state: Optional[str] = None
    conf_name: Optional[str] = None
    comments: Optional[int] = 0
    labels: Optional[List[Label]] = None
    # ReadOnly: with defaults
    lab_name: Optional[str] = None
    numbering: Optional[int] = None
    report_date: Optional[str] = None
    sync_message: Optional[str] = None
    sync_status: Optional[str] = None
    test_suite_name: Optional[str] = None
    update_date: Optional[str] = None

    API_ENDPOINT = "defect"
    FIELDS_READ_ONLY = [
        "lab_name", "numbering", "report_date", "sync_message", "sync_status", "test_suite_name",
        "update_date",
    ]
    ALLOWED_PARAMS = [
        "id", "branch", "user", "run", "lab", "report_date_gte", "report_date_lte",
        "update_date_gt", "update_date_lte", "labels_name",
    ]


@dataclass
class Requirement(BaseModel):
    """A requirement of a branch."""
    # Mandatory: no default
    name: str
    branch_id: str
    # Optional: with default
    id: Optional[str] = None
    parent_id: Optional[str] = None
    assign_user_id: Optional[str] = None
    description: Optional[str] = None
    bug_tracker_url: Optional[str] = None
    req_type: Optional[str] = None
    risk: Optional[str] = None
    priority: Optional[str] = None
    attachments: Optional[List[Attachment]] = None
    labels: Optional[List[Label]] = None
    # ReadOnly: with defaults
    full_name: Optional[str] = None
    total: Optional[int] = 0
    passed: Optional[int] = 0
    failed: Optional[int] = 0
    wontdo: Optional[int] = 0
    not_run: Optional[int] = 0
    blocked: Optional[int] = 0
    defects: Optional[int] = 0
    update_date: Optional[str] = None
    update_user_id: Optional[str] = None
    resource_uri: Optional[str] = None

    API_ENDPOINT = "req"
    FIELDS_READ_ONLY = [
        "full_name", "total", "passed", "failed", "wontdo", "not_run", "blocked", "defects",
        "update_date", "update_user_id", "resource_uri",
    ]
    ALLOWED_PARAMS = ["id", "branch", "parent", "name", "name__contains"]


@dataclass
class Suite(BaseModel):
    """A suite of a branch."""
    # Mandatory: no default
    name: str
    branch_id: str
    # Optional: with default
    id: Optional[str] = None
    parent_id: Optional[str] = None
    description: Optional[str] = None
    preconditions: Optional[str] = None
    # ReadOnly: with defaults
    full_path: Optional[str] = None
    level: Optional[int] = None
    create_date: Optional[str] = None
    resource_uri: Optional[str] = None

    API_ENDPOINT = "suite"
    FIELDS_READ_ONLY = ["full_path", "level", "create_date", "resource_uri"]
    ALLOWED_PARAMS = ["id", "branch", "parent"]


@dataclass
class Lab(BaseModel):
    """A lab of a branch."""
    # Mandatory: no default
    name: str
    branch_id: str
    # Optional: with default
    id: Optional[str] = None
    parent_id: Optional[str] = None
    instructions: Optional[str] = None
    product_version: Optional[str] = None
    # ReadOnly: with defaults
    archived: Optional[bool] = False
    due_date: Optional[str] = None
    full_name: Optional[str] = None
    create_date: Optional[str] = None
    settings: Optional[Dict[str, Any]] = None
    data: Optional[Dict[str, Any]] = None
    resource_uri: Optional[str] = None

    API_ENDPOINT = "lab"
    FIELDS_READ_ONLY = [
        "archived", "due_date", "full_name", "create_date", "settings", "data", "resource_uri",
    ]
    ALLOWED_PARAMS = ["id", "branch", "parent", "name", "name__contains"]


@dataclass
class LabSummary(BaseModel):
    """The summary of a lab - the statistics of its testers."""
    id: Optional[str] = None
    name: Optional[str] = None
    product_version: Optional[str] = None
    testers: Optional[List[Tester]] = None

    API_ENDPOINT = "lab_summary"


@dataclass
class Project(BaseModel):
    """A project."""
    # Mandatory: no default
    id: int
    name: str
    # Optional: with default
    description: Optional[str] = None
    branchs: Optional[List[Dict[str, Any]]] = None

    API_ENDPOINT = "project"
    ALLOWED_PARAMS = ["name", "name_icontains"]

    @classmethod
    def from_dict(cls, data: Dict[str, Any]):
        obj = super().from_dict(data)
        if obj.branchs:
            obj.branchs = [
                {k: branch.get(k) for k in ("id", "name")}
                for branch in obj.branchs
            ]
        return obj


@dataclass
class User(BaseModel):
    """A user of a company."""
    # Mandatory: no default
    id: int
    name: str
    email: str

    API_ENDPOINT = "user"
    ALLOWED_PARAMS = ["name", "email"]


@dataclass
class Branch(BaseModel):
    """A branch of a project."""
    # Mandatory: no default
    id: int
    name: str
    project_id: str
    # Optional: with default
    description: Optional[str] = None

    API_ENDPOINT = "branch"
    ALLOWED_PARAMS = ["name", "project_id"]
