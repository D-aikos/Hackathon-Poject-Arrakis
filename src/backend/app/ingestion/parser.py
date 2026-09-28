import io
import pandas as pd
from typing import List

from src.backend.app.services.ports import IngestionPort
from src.backend.app.schemas.evidence import EvidenceRecord
from src.backend.app.schemas.common import EvidenceType

class CSVParser(IngestionPort):
    def parse_file(self, content: bytes, filename: str) -> List[EvidenceRecord]:
        records = []
        text = content.decode('utf-8', errors='replace')
        
        lower_name = filename.lower()
        if "transaction" in lower_name:
            ev_type = EvidenceType.TRANSACTION
            prefix = "TXN"
            id_col = "transaction_id"
        elif "call" in lower_name:
            ev_type = EvidenceType.CALL
            prefix = "CALL"
            id_col = "call_id"
        elif "sim" in lower_name:
            ev_type = EvidenceType.SIM
            prefix = "SIMREC"
            id_col = "sim_id"
        elif "device" in lower_name:
            ev_type = EvidenceType.DEVICE
            prefix = "DEV"
            id_col = "event_id"
        elif "person" in lower_name:
            ev_type = EvidenceType.PERSON
            prefix = "PER"
            id_col = "person_id"
        elif "ip" in lower_name:
            ev_type = EvidenceType.IP
            prefix = "IPLOG"
            id_col = "log_id"
        else:
            ev_type = EvidenceType.LOCATION
            prefix = "LOC"
            id_col = "location_id"

        df = pd.read_csv(io.StringIO(text), dtype=str, keep_default_na=False)
        for i, row in df.iterrows():
            raw_dict = row.to_dict()
            key = raw_dict.get(id_col, "")
            if key and key.upper().startswith(f"{prefix}-"):
                ev_id = key
            elif key:
                ev_id = f"{prefix}-{key}"
            else:
                ev_id = f"{prefix}-R{i+1:05d}"
            
            ts = None
            ts_str = raw_dict.get('timestamp') or raw_dict.get('activation_time') or raw_dict.get('event_timestamp')
            if ts_str:
                try:
                    ts = pd.to_datetime(ts_str, utc=True, errors='coerce')
                    if pd.notna(ts):
                        ts = ts.to_pydatetime()
                    else:
                        ts = None
                except:
                    pass

            record = EvidenceRecord(
                evidence_id=ev_id,
                source_file=filename,
                source_row=i+1,
                type=ev_type,
                timestamp=ts,
                attributes=raw_dict.copy(),
                raw=raw_dict
            )
            records.append(record)
            
        return records
