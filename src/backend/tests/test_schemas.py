from src.backend.app.schemas.graph import Entity, Relationship, is_valid_endpoint
from src.backend.app.schemas.common import EntityType, RelationshipType

def test_is_valid_endpoint():
    assert is_valid_endpoint(RelationshipType.TRANSFERRED_TO, EntityType.ACCOUNT, EntityType.ACCOUNT) == True
