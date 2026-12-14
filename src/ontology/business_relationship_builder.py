from ontology.business_relationship import (
    BusinessRelationship
)

from ontology.entity_discovery import (
    discover_entity
)

from ontology.relationship_naming import (
    discover_relationship
)


def build_relationships(
    relationships
):
    """Enrich table-column endpoint pairs with cached entity names and relationship labels."""

    output = []

    entity_cache = {}

    for source, target in relationships:

        source_table = (
            source.split(".")[0]
        )

        source_column = (
            source.split(".")[1]
        )

        target_table = (
            target.split(".")[0]
        )

        target_column = (
            target.split(".")[1]
        )

        if (
            "LocalDateTable"
            in source_table
            or
            "LocalDateTable"
            in target_table
        ):

            continue

        if (
            source_table
            not in entity_cache
        ):

            entity_cache[
                source_table
            ] = discover_entity(
                source_table
            )

        if (
            target_table
            not in entity_cache
        ):

            entity_cache[
                target_table
            ] = discover_entity(
                target_table
            )

        source_entity = (
            entity_cache[
                source_table
            ]
        )

        target_entity = (
            entity_cache[
                target_table
            ]
        )

        relationship = (
            discover_relationship(
                source_entity,
                target_entity
            )
        )

        description = (
            f"Links {source_entity} records "
            f"to related {target_entity} records "
            f"using business identifiers "
            f"to support reporting, "
            f"analysis and process navigation."
        )

        output.append(

            BusinessRelationship(

                source_entity=
                source_entity,

                source_table=
                source_table,

                source_column=
                source_column,

                relationship=
                relationship,

                target_entity=
                target_entity,

                target_table=
                target_table,

                target_column=
                target_column,

                description=
                description

            )

        )

    return output