import { ModulePlaceholder } from "@/components/shared/module-placeholder";

export function AnalyticsPage() {
  return (
    <ModulePlaceholder
      title="Analytics"
      description="Business overview, revenue charts and appointment utilisation."
      owner="Student 5"
      branch="feature/frontend-dashboard"
      feature="analytics"
      items={[
        "Overview KPIs and booking trends",
        "Revenue reports in integer minor units",
        "Utilisation by employee and service",
        "Date-range and timezone filters",
        "Read-only aggregations scoped by business_id",
      ]}
    />
  );
}
