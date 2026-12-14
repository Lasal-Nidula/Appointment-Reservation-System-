import { ModulePlaceholder } from "@/components/shared/module-placeholder";

export function ServicesPage() {
  return (
    <ModulePlaceholder
      title="Services"
      description="Define durations, buffers, pricing and employee assignments."
      owner="Student 3"
      branch="feature/employee-services"
      feature="services"
      items={[
        "Service creation and catalogue management",
        "Duration and buffer configuration",
        "Price stored in integer minor units",
        "Active/inactive service lifecycle",
        "Employee-service assignment",
      ]}
    />
  );
}
