export interface DashboardStats {
  total_traffic: number;
  active_connections: number;
  threats_today: number;
  high_risk_alerts: number;
  ai_confidence: number;
  detection_accuracy: number;
}

export interface AttackDistribution {
  attack_type: string;
  count: number;
  percentage: number;
}

export interface ProtocolDistribution {
  protocol: string;
  count: number;
  percentage: number;
}

export interface HourlyRate {
  hour: number;
  normal: number;
  attack: number;
  total: number;
}

export interface DailyTrend {
  date: string;
  normal: number;
  attack: number;
  total: number;
}

export interface TimeSeriesPoint {
  timestamp: string;
  value: number;
  label: string;
}

export interface StatisticsResponse {
  dashboard: DashboardStats;
  attack_distribution: AttackDistribution[];
  protocol_distribution: ProtocolDistribution[];
  hourly_rate: HourlyRate[];
  daily_trends: DailyTrend[];
  threat_timeline: TimeSeriesPoint[];
  traffic_volume: TimeSeriesPoint[];
}
