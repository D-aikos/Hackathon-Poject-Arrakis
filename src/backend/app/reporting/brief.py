from datetime import datetime, timezone
import json
from typing import Dict, Any

class BriefGenerator:
    def generate_markdown(self, case, result, evidence_index: Dict[str, Any]) -> str:
        now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
        md = []
        
        case_id = getattr(case, 'case_id', getattr(case, 'id', 'UNKNOWN-CASE'))
        case_name = getattr(case, 'name', 'Case Investigation')
        agent_name = getattr(result.meta, 'agent', 'Google Gemini')
        prompt_ver = getattr(result.meta, 'prompt_version', '1.0')
        schema_ver = getattr(result.meta, 'schema_version', '0.1.0')
        
        # 1. Header Card
        md.append(f"# Investigative Case Brief: {case_name}")
        md.append(f"**Case Reference:** `{case_id}` | **Generated At:** `{now_utc}`")
        md.append(f"**Agent Engine:** `{agent_name}` (Prompt v{prompt_ver}) | **Schema:** `v{schema_ver}`")
        md.append("\n---\n")
        
        # 2. Executive Summary
        md.append("## 1. Executive Summary")
        summary_text = getattr(result, 'summary', 'Comprehensive graph-based forensic intelligence investigation.')
        md.append(f"{summary_text}\n")
        md.append(f"*Forensic Scope: Automatically reconstructed from {len(result.entities)} identified entities, {len(result.relationships)} cross-source connections, and {len(evidence_index)} source records.*")
        md.append("\n---\n")
        
        # 3. Fraud Pattern Analysis
        fp = getattr(result, 'fraud_pattern', None)
        md.append("## 2. Fraud Pattern & Modus Operandi")
        if fp:
            confidence_pct = f"{fp.confidence:.0%}" if isinstance(fp.confidence, (int, float)) else str(fp.confidence)
            md.append(f"### Detected Pattern: **{fp.name}**")
            md.append(f"- **Confidence Assessment:** `{confidence_pct}`")
            md.append(f"- **Pattern Summary:** {fp.description}\n")
            if getattr(fp, 'indicators', None):
                md.append("#### Key Modus Operandi Indicators:")
                for ind in fp.indicators:
                    md.append(f"- [x] {ind}")
            if getattr(fp, 'evidence_ids', None):
                md.append(f"\n*Primary Cited Evidence:* {', '.join(f'`{eid}`' for eid in fp.evidence_ids)}")
        else:
            md.append("*No specific fraud classification assigned.*")
        md.append("\n---\n")
        
        # 4. Suspected Network Hierarchy & Key Suspects
        hierarchy = getattr(result, 'hierarchy', None)
        md.append("## 3. Suspected Network Hierarchy & Roles")
        if hierarchy and (hierarchy.coordinator_entity_ids or hierarchy.nodes):
            if hierarchy.coordinator_entity_ids:
                coordinators = ', '.join(f"`{c}`" for c in hierarchy.coordinator_entity_ids)
                md.append(f"**Key Coordinator / Mastermind Entities:** {coordinators}\n")
            
            if hierarchy.nodes:
                md.append("| Entity ID | Suspected Role | Parent Hub | Confidence | Investigative Rationale |")
                md.append("| :--- | :--- | :--- | :--- | :--- |")
                for node in hierarchy.nodes:
                    conf = f"{node.confidence:.0%}" if isinstance(node.confidence, (int, float)) else str(node.confidence)
                    parent = f"`{node.parent_entity_id}`" if node.parent_entity_id else "*Root*"
                    role_str = getattr(node.role, 'value', str(node.role)).replace('_', ' ').title()
                    md.append(f"| `{node.entity_id}` | **{role_str}** | {parent} | `{conf}` | {node.rationale} |")
            else:
                md.append("*Hierarchy structure reconstructed without intermediate operational child tiers.*")
        else:
            # Fallback table from high-degree entities
            deg = {}
            for r in result.relationships:
                deg[r.source_entity_id] = deg.get(r.source_entity_id, 0) + 1
                deg[r.target_entity_id] = deg.get(r.target_entity_id, 0) + 1
            top_hubs = sorted(result.entities, key=lambda e: deg.get(e.id, 0), reverse=True)[:5]
            md.append("| Entity Value | Type | Network Degree | Suspected Forensic Classification |")
            md.append("| :--- | :--- | :--- | :--- |")
            for h in top_hubs:
                md.append(f"| `{h.value}` | `{h.type.value if hasattr(h.type, 'value') else h.type}` | {deg.get(h.id, 0)} links | **Suspected Hub / Conduit** |")
        md.append("\n---\n")
        
        # 5. Timeline of Suspicious Events
        timeline = getattr(result, 'timeline', [])
        md.append("## 4. Chronological Event Timeline")
        if timeline:
            md.append("| Timestamp (UTC) | Event Classification | Key Entities Involved | Forensic Description | Evidence Ref |")
            md.append("| :--- | :--- | :--- | :--- | :--- |")
            for evt in timeline:
                ts_str = evt.timestamp.strftime("%Y-%m-%d %H:%M:%S") if isinstance(evt.timestamp, datetime) else str(evt.timestamp)
                ents = ', '.join(f"`{e}`" for e in evt.entity_ids[:3]) if evt.entity_ids else "N/A"
                evs = ', '.join(f"`{ev}`" for ev in evt.evidence_ids[:2])
                md.append(f"| `{ts_str}` | **{evt.event_type}** | {ents} | {evt.description} | {evs} |")
        else:
            md.append("*No chronological timeline events were formally mapped for this case.*")
        md.append("\n---\n")
        
        # 6. Detailed Suspicious Findings & Anomalies
        findings = getattr(result, 'findings', [])
        md.append("## 5. Detailed Forensic Findings")
        if findings:
            for idx, finding in enumerate(findings):
                sev = getattr(finding.severity, 'value', str(finding.severity)).upper()
                conf = f"{finding.confidence:.0%}" if isinstance(finding.confidence, (int, float)) else str(finding.confidence)
                basis_str = getattr(finding.basis, 'value', str(finding.basis)).replace('_', ' ').title()
                
                md.append(f"### 5.{idx+1} {finding.title}")
                md.append(f"- **Severity Level:** `{sev}` | **Confidence:** `{conf}` | **Reasoning Basis:** `{basis_str}`")
                md.append(f"\n{finding.description}\n")
                if getattr(finding, 'uncertainty_note', None):
                    md.append(f"> **Forensic Note / Caveat:** *{finding.uncertainty_note}*\n")
                if finding.evidence_ids:
                    md.append(f"**Referenced Evidence Items:** {', '.join(f'`{eid}`' for eid in finding.evidence_ids)}\n")
        else:
            md.append("*No granular anomalies or red flags surfaced during this pass.*")
        md.append("\n---\n")
        
        # 7. Recommended Investigative & Enforcement Actions
        recs = getattr(result, 'recommendations', [])
        md.append("## 6. Actionable Investigative Recommendations")
        if recs:
            for idx, rec in enumerate(recs):
                prio = getattr(rec.priority, 'value', str(rec.priority)).upper()
                md.append(f"#### 6.{idx+1} [{prio} PRIORITY] {rec.action}")
                md.append(f"- **Investigative Rationale:** {rec.rationale}")
                if getattr(rec, 'evidence_ids', None):
                    md.append(f"- **Supporting Evidence:** {', '.join(f'`{eid}`' for eid in rec.evidence_ids)}")
                md.append("")
        else:
            md.append("1. **Account Freeze:** Immediately request freeze of primary mule routing accounts.\n2. **Telecom Subpoena:** Issue Section 91 notices for Call Detail Records (CDR) and cell-tower logs for identified suspect SIMs.\n3. **Device Fingerprinting:** Flag and blacklist IMEI and MAC addresses observed during concurrent logins.")
        md.append("\n---\n")
        
        # 8. Evidence Appendix
        md.append("## 7. Evidence Citations Appendix")
        refs = set()
        if fp and getattr(fp, 'evidence_ids', None):
            refs.update(fp.evidence_ids)
        for f in findings:
            refs.update(f.evidence_ids)
        for r in recs:
            if getattr(r, 'evidence_ids', None):
                refs.update(r.evidence_ids)
        for t in timeline:
            refs.update(t.evidence_ids)
            
        if not refs:
            md.append("*No direct record citations are referenced.*")
        else:
            md.append("| Evidence ID | Source File & Location | Record Type | Forensic Attributes / Payload |")
            md.append("| :--- | :--- | :--- | :--- |")
            for ev_id in sorted(refs)[:40]:
                ev = evidence_index.get(ev_id)
                if ev:
                    loc = f"`{ev.source_file}` (Row {ev.source_row})"
                    ev_type = ev.type.value if hasattr(ev.type, 'value') else str(ev.type)
                    raw_summary = json.dumps(ev.attributes or ev.raw, default=str)
                    if len(raw_summary) > 75:
                        raw_summary = raw_summary[:72] + "..."
                    md.append(f"| `{ev_id}` | {loc} | `{ev_type}` | `{raw_summary}` |")
                else:
                    md.append(f"| `{ev_id}` | *Unindexed Record* | `RECORD` | *Details logged in evidence index* |")
            if len(refs) > 40:
                md.append(f"\n*... and {len(refs) - 40} additional cited evidence records in repository.*")
        md.append("\n---\n")
        
        # 9. Limitations & Warnings
        md.append("## 8. Limitations & Intelligence Warnings")
        limitations = getattr(result, 'limitations', [])
        if limitations:
            for lim in limitations:
                md.append(f"- [!] {lim}")
        else:
            md.append("- [!] Synthetic data demo environment. Real-world verification against bank core systems required.")
            md.append("- [!] AI inferences represent probabilistic link reasoning and require legal corroboration.")
            
        # 10. Official Statutory Disclaimer
        md.append("\n---\n")
        md.append("### Legal & Statutory Notice")
        md.append("> **CONFIDENTIAL INVESTIGATIVE MATERIAL:** This investigative case brief is automatically compiled by a decision-support prototype. Findings are suspected anomalies and require formal human verification, forensic audit, and legal review before filing an official First Information Report (FIR) or initiating enforcement.")
        
        return "\n".join(md)
