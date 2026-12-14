def build_entity_catalogue(
    tables
):
    """Return the names of all supplied semantic-model tables."""

    entities = []

    for table in tables:

        entities.append(
            table.name
        )

    return entities