from collections import Counter
from importlib import import_module
from unittest.mock import patch

import pytest
import test_model_query_migration as suite

wrong = {
    "ordered declared roles": lambda fact: list(fact.get("roles") or []),
    "required reference facts": lambda declaration: declaration.get("fact_types"),
    "IR fact map": lambda snapshot: {row.id: row for row in reversed(snapshot.fact_types)},
    "verbalization facts": lambda model: list(model.fact_types),
}
counts = Counter()
for row in suite.QUALIFIED:
    module = import_module(row["path"].removeprefix("src/").removesuffix(".py").replace("/", "."))
    group = row["proposed_route"]
    target = module
    *prefix, name = suite.ROUTES[group].split(".")
    for part in prefix:
        target = getattr(target, part)
    with patch.object(target, name, wrong[group]):
        try:
            suite.test_qualified_lookup(row)
        except (AssertionError, pytest.fail.Exception):
            counts[group] += 1
        else:
            raise AssertionError(row)
    suite.test_qualified_lookup(row)
print(counts, "all controls restored")
