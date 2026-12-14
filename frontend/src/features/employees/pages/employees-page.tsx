import { ModulePlaceholder } from "@/components/shared/module-placeholder";

export function EmployeesPage() {
  return (
    <ModulePlaceholder
      title="Employees"
      description="Manage staff profiles, roles, weekly availability and leave."
      owner="Student 3"
      branch="feature/employee-services"
      feature="employees"
      items={[
        "Employee registration and profile management",
        "Role and job-title assignment",
        "Weekly working hours and availability",
        "Leave and time-off management",
        "Service assignment per employee",
      ]}
    />
  );
}
