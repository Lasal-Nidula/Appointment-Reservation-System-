export interface HealthResponse {
  status: "healthy" | "degraded";
  service: string;
  database: "connected" | "disconnected";
}
