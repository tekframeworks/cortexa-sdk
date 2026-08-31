# src/cortexa/types/live.py

from pydantic import BaseModel, Field


class LiveConnectConfig(BaseModel):
    response_modalities: list[str] = Field(default_factory=lambda: ["TEXT"])
    system_instruction: str | None = None


class LiveServerContent(BaseModel):
    text: str | None = None
    node: str | None = None  # e.g. "DecisionGate", "Composer"
    status: str | None = None
    turn_complete: bool = False


class LiveServerResponse(BaseModel):
    type: str  # "server_content", "system", "error"
    server_content: LiveServerContent | None = None
    raw_data: dict | None = Field(default=None, exclude=True)

    @property
    def text(self) -> str:
        if self.server_content and self.server_content.text:
            return self.server_content.text
        return ""
