"""
Enums, no dependencies.
"""

import enum
from sqlalchemy import Enum

class RemoteLevelEnum(enum.Enum):
    no_filter = 0
    on_site = 1
    hybrid = 2
    full_remote = 3
