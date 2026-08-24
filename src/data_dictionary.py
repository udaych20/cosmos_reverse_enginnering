"""Build tabular data dictionaries from inferred schemas."""

from __future__ import annotations

from typing import Any

import pandas as pd


class DataDictionary:
    def build(self, schema: dict[str, list[str]], container: str = "") -> pd.DataFrame:
        return pd.DataFrame(
            [
                {"Container": container, "Field": field, "Types": ", ".join(types)}
                for field, types in schema.items()
            ],
            columns=["Container", "Field", "Types"],
        )

