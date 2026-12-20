from pydantic import BaseModel, ConfigDict, Field


class AssetCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    name: str = Field(min_length=2, max_length=120)
    category: str = Field(min_length=2, max_length=60)
    serial_number: str | None = Field(default=None, max_length=120)
    assigned_to: str | None = Field(default=None, max_length=120)
    status: str = Field(default="active", pattern="^(active|maintenance|retired)$")


class AssetUpdate(AssetCreate):
    pass


class IncidentCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    title: str = Field(min_length=3, max_length=180)
    description: str = Field(default="", max_length=4000)
    priority: str = Field(default="medium", pattern="^(low|medium|high|critical)$")
    status: str = Field(default="open", pattern="^(open|in_progress|resolved|closed)$")
    assignee: str | None = Field(default=None, max_length=120)
    asset_id: str | None = Field(default=None, max_length=64)


class IncidentUpdate(IncidentCreate):
    pass
