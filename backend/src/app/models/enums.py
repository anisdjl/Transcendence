"""
Enums, no dependencies.
"""

import enum


class RemoteLevelEnum(enum.IntEnum):
    on_site = 0
    hybrid = 1
    full_remote = 2
