export interface Alert {
  id: number;
  attack_type: string;
  attack_category: string;
  severity: 'critical' | 'high' | 'medium' | 'low' | 'info';
  confidence: number;
  source_ip: string | null;
  dest_ip: string | null;
  source_port: number | null;
  dest_port: number | null;
  protocol: string | null;
  is_resolved: boolean;
  details: string | null;
  mitre_technique: string | null;
  timestamp: string;
}

export interface AlertsResponse {
  alerts: Alert[];
  total: number;
  page: number;
  limit: number;
  total_pages: number;
}
