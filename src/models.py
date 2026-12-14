from enum import Enum, StrEnum, auto
from dataclasses import dataclass
from datetime import date



class AssetClass(StrEnum):
    EQUITY = "equity"
    FX = "fx"
    UNKNOWN = auto()

AssetClass.EQUITY
AssetClass.FX
AssetClass.UNKNOWN

@dataclass
class Instrument:
    symbol: str
    asset_class: AssetClass
    currency: str
    source: str = "yfinance" #defaults to yfianace

@dataclass(frozen=True)
class PriceBar:
    symbol: str
    date: date
    open: float
    high: float
    low: float
    close: float
    adj_close: float
    volume: int | None

    def __post_init__(self) -> None:
        if self.high < self.low:
            raise ValueError(
                f"high ({self.high}) cannot be less than ({self.low})"
            )