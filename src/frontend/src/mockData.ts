export const mockInvestigationData = {
  case_id: "CASE-10293",
  summary: "Initial analysis reveals a coordinated SIM swap fraud network spanning 3 major nodes. Funds were swiftly moved to secondary accounts before cash-out.",
  entities: [
    { id: "p1", type: "PERSON", value: "Rahul Kumar", attributes: { risk: "HIGH", role: "COORDINATOR" } },
    { id: "p2", type: "PERSON", value: "Amit Singh", attributes: { risk: "MEDIUM", role: "MULE" } },
    { id: "ph1", type: "PHONE", value: "+91-9876543210", attributes: { carrier: "Jio" } },
    { id: "ph2", type: "PHONE", value: "+91-9999988888", attributes: { carrier: "Airtel" } },
    { id: "acc1", type: "ACCOUNT", value: "GEMINI-123456789", attributes: { bank: "GEMINI", balance: "0" } },
    { id: "acc2", type: "ACCOUNT", value: "HDFC-98765432", attributes: { bank: "HDFC", balance: "45000" } }
  ],
  relationships: [
    { id: "r1", source_entity_id: "p1", target_entity_id: "ph1", relationship_type: "OWNS", confidence: 0.95 },
    { id: "r2", source_entity_id: "p2", target_entity_id: "ph2", relationship_type: "OWNS", confidence: 0.90 },
    { id: "r3", source_entity_id: "p1", target_entity_id: "acc1", relationship_type: "OWNS", confidence: 1.0 },
    { id: "r4", source_entity_id: "p2", target_entity_id: "acc2", relationship_type: "OWNS", confidence: 1.0 },
    { id: "r5", source_entity_id: "ph1", target_entity_id: "ph2", relationship_type: "CALLED", confidence: 0.85 },
    { id: "r6", source_entity_id: "acc1", target_entity_id: "acc2", relationship_type: "FUNDS_FLOW_TO", confidence: 0.99 }
  ],
  fraud_pattern: {
    name: "Jamtara Style SIM Swap & Fast Transfer",
    description: "The pattern exhibits rapid succession of account takeover followed by immediate fund dispersion to mule accounts.",
    confidence: 0.92,
    indicators: ["Same-day SIM swap", "High-frequency transfers post-login", "Immediate withdrawal"]
  },
  findings: [
    {
      id: "f1",
      title: "Coordinated Account Takeover",
      description: "Rahul Kumar's device initiated a password reset for Amit's account shortly after a suspicious SIM reissue.",
      severity: "CRITICAL",
      confidence: 0.95
    },
    {
      id: "f2",
      title: "Mule Account Cash-out",
      description: "Funds transferred to HDFC-98765432 were withdrawn via ATM within 30 minutes.",
      severity: "HIGH",
      confidence: 0.88
    }
  ],
  recommendations: [
    {
      id: "rec1",
      action: "Freeze Account HDFC-98765432",
      priority: "P1",
      rationale: "Account is actively being used to siphon funds."
    },
    {
      id: "rec2",
      action: "Block Device IMEI associated with Rahul Kumar",
      priority: "P2",
      rationale: "Device has been linked to 3 other fraudulent logins."
    }
  ],
  timeline: [
    { id: "t1", timestamp: "2026-09-28T10:00:00Z", event_type: "SIM_REISSUE", description: "SIM reissued for +91-9876543210" },
    { id: "t2", timestamp: "2026-09-28T10:15:00Z", event_type: "LOGIN", description: "Login to GEMINI-123456789 from new IP" },
  ],
  hierarchy: {
    nodes: [
      { id: "h1", entity_id: "p1", role: "COORDINATOR", parent_entity_id: null, confidence: 0.95, rationale: "Central node connecting multiple mules and accounts." },
      { id: "h2", entity_id: "p2", role: "MULE", parent_entity_id: "p1", confidence: 0.90, rationale: "Receives funds from victim and forwards them under direction of coordinator." }
    ]
  },
  evidence: [
    { id: "ev1", source_file: "transactions.csv", source_row: 12, attributes: { amount: "45000", sender: "GEMINI-123", receiver: "HDFC-987" }, raw: "2026-09-28T10:20:00Z,GEMINI-123,HDFC-987,45000,UPI", timestamp: "2026-09-28T10:20:00Z" }
  ]
};
