from events.typed_rows import Row_event, make_population

row = Row_event(key="region:7", seq=1)
population = make_population([row], covers=["event", "import"])
