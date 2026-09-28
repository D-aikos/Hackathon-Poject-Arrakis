import pytest
from src.backend.app.ingestion.parser import CSVParser
from src.backend.app.graph.builder import DeterministicGraphBuilder
from src.backend.app.schemas.common import EvidenceType

def test_csv_parser_transaction():
    parser = CSVParser()
    csv_content = b"transaction_id,sender_account,receiver_account,upi_id,amount,timestamp\n101,ACC-1,ACC-2,user@upi,100,2026-01-01T10:00:00Z"
    records = parser.parse_file(csv_content, "transactions.csv")
    assert len(records) == 1
    assert records[0].type == EvidenceType.TRANSACTION
    assert records[0].evidence_id == "TXN-101"
    assert records[0].attributes["sender_account"] == "ACC-1"

def test_graph_builder_transaction():
    parser = CSVParser()
    csv_content = b"transaction_id,sender_account,receiver_account,upi_id,amount,timestamp\n101,ACC-1,ACC-2,user@upi,100,2026-01-01T10:00:00Z"
    records = parser.parse_file(csv_content, "transactions.csv")
    
    builder = DeterministicGraphBuilder()
    entities, relationships = builder.build_graph(records)
    
    # Entities: Sender, Receiver, UPI
    assert len(entities) == 3
    
    # Relationships: TRANSFERRED_TO (Sender -> Receiver), HAS_UPI (Receiver -> UPI)
    assert len(relationships) == 2
