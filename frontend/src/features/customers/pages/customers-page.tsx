import { ModulePlaceholder } from "@/components/shared/module-placeholder";

export function CustomersPage() {
  return (
    <ModulePlaceholder
      title="Customers"
      description="Tenant customer directory, contact details and booking history."
      owner="Student 4"
      branch="feature/appointments"
      feature="customers"
      items={[
        "Customer registration and profiles",
        "Unique email per business",
        "Contact method validation",
        "Appointment booking history",
        "Search and segmentation tags",
      ]}
    />
  );
}
