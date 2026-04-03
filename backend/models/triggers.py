from pydantic import BaseModel


class TriggerSimulate(BaseModel):
    trigger_type: str   # rainfall | aqi | heatwave | traffic | curfew
    value: float
    unit: str
