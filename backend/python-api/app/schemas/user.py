from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, SecretStr, StringConstraints

Name = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True, min_length=1, max_length=100, pattern=r"^[^\x00-\x1f]+$"
    ),
]
RecordId = Annotated[int, Field(ge=1, le=2**63 - 1)]


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Login(Input):
    email: EmailStr
    password: SecretStr = Field(min_length=12, max_length=128)


class Registration(Login):
    display_name: Name


class Profile(Input):
    display_name: Name
    location: Name | None = None


class Identity(Profile):
    id: int
    role: str
    email: str


class Session(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
    expires_in: int = 3600


class Resume(Input):
    resume_text: Annotated[
        str,
        StringConstraints(
            strip_whitespace=True, min_length=1, max_length=20000, pattern=r"^[^\x00]+$"
        ),
    ]


class Submission(Input):
    job_id: RecordId
    resume_id: RecordId
    share_resume: Literal[True]


class Decision(Input):
    status: Literal["shortlisted", "interview", "offered", "rejected"]
