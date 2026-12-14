import { ModulePlaceholder } from "@/components/shared/module-placeholder";

export function AppointmentsPage() {
  return (
    <ModulePlaceholder
      title="Appointments"
      description="Calendar, booking dialog, rescheduling, cancellation and availability search."
      owner="Student 4"
      branch="feature/appointments"
      feature="appointments"
      items={[
        "Appointment calendar (day / week view)",
        "Create, edit and cancel appointments",
        "Availability search with timezone handling",
        "Double-booking and concurrent booking protection",
        "Booking history and status transitions",
      ]}
    />
  );
}
