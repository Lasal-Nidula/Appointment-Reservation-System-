import { ModulePlaceholder } from "@/components/shared/module-placeholder";

export function BusinessSettingsPage() {
  return (
    <ModulePlaceholder
      title="Business settings"
      description="Tenant profile, timezone, currency, booking rules and cancellation policy."
      owner="Student 2"
      branch="feature/auth-business"
      feature="businesses"
      items={[
        "Business profile and public booking slug",
        "Timezone and currency configuration",
        "Booking lead time and cancellation policy",
        "Reminder lead time settings",
        "Owner-only access to tenant settings",
      ]}
    />
  );
}
