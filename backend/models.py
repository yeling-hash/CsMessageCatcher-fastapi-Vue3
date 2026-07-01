"""数据库模型 —— 国内 / 国外两张饰品表"""

from sqlalchemy import String, Float, Integer, Enum as SaEnum
from sqlalchemy.orm import Mapped, mapped_column
import enum

from database import Base


class Wear(str, enum.Enum):
    """CS 饰品磨损度（5 档）"""
    FN = "FN"  # 崭新出厂
    MW = "MW"  # 略有磨损
    FT = "FT"  # 久经沙场
    WW = "WW"  # 破损不堪
    BS = "BS"  # 战痕累累


class DomesticSkin(Base):
    """国内平台饰品价格表"""
    __tablename__ = "domestic_skins"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(256), nullable=False, comment="饰品名称")
    wear: Mapped[Wear] = mapped_column(SaEnum(Wear), nullable=False, comment="磨损度")
    c5_price: Mapped[float] = mapped_column(Float, nullable=True, comment="C5 价格")
    buff_price: Mapped[float] = mapped_column(Float, nullable=True, comment="Buff 价格")
    uu_price: Mapped[float] = mapped_column(Float, nullable=True, comment="UU 价格")
    price_high: Mapped[float] = mapped_column(Float, nullable=True, comment="国内最高价")
    price_low: Mapped[float] = mapped_column(Float, nullable=True, comment="国内最低价")

    def __repr__(self):
        return f"<DomesticSkin {self.name} ({self.wear.value})>"


class ForeignSkin(Base):
    """国外平台（CSFloat）饰品价格表"""
    __tablename__ = "foreign_skins"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(256), nullable=False, comment="饰品名称")
    wear: Mapped[Wear] = mapped_column(SaEnum(Wear), nullable=False, comment="磨损度")
    price: Mapped[float] = mapped_column(Float, nullable=True, comment="CSFloat 价格")

    def __repr__(self):
        return f"<ForeignSkin {self.name} ({self.wear.value})>"
