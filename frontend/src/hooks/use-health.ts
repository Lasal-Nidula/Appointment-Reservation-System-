import { useQuery } from "@tanstack/react-query";

import { fetchHealth } from "@/services/health.service";

export function useHealth() {
  return useQuery({
    queryKey: ["system", "health"],
    queryFn: fetchHealth,
    refetchInterval: 30_000,
    retry: 1,
    staleTime: 15_000,
  });
}
