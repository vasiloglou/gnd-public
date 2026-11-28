from structured.typed_rows import Row_event, Value_key, make_population

key = Value_key(region="eu", id=3)
population = make_population([Row_event(key=key)], covers=["event"])
