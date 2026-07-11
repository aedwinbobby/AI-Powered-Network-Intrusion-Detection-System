export interface PredictionResponse {
  prediction: string;
  attack_type: string;
  confidence: number;
  attack_probability: number;
  severity: string;
  risk_level: string;
  timestamp: string;
  inference_time_ms: number;
  insight: AIInsight | null;
}

export interface AIInsight {
  summary: string;
  risk_level: string;
  recommended_actions: string[];
  mitre_technique_id: string;
  mitre_technique_name: string;
  mitre_tactic: string;
  mitre_url: string;
  mitigation_steps: string[];
}

export interface PredictionLog {
  id: number;
  prediction: string;
  attack_type: string;
  confidence: number;
  attack_probability: number;
  model_used: string | null;
  inference_time_ms: number | null;
  source_ip: string | null;
  dest_ip: string | null;
  protocol: string | null;
  timestamp: string;
}
