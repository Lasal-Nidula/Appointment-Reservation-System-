import { createBrowserRouter } from "react-router-dom";

import { AnalyticsPage } from "@/features/analytics";
import { AppointmentsPage } from "@/features/appointments";
import { LoginPage, RegisterPage } from "@/features/auth";
import { BusinessSettingsPage, DashboardHomePage } from "@/features/businesses";
import { CustomersPage } from "@/features/customers";
import { EmployeesPage } from "@/features/employees";
import { ServicesPage } from "@/features/services";
import { AuthLayout } from "@/layouts/auth-layout";
import { DashboardLayout } from "@/layouts/dashboard-layout";
import { PublicLayout } from "@/layouts/public-layout";
import { LandingPage } from "@/pages/landing-page";
import { NotFoundPage } from "@/pages/not-found-page";

/**
 * SHARED FILE: Student 5 owns routing during the frontend phase.
 * Feature modules must be mounted exactly once; coordinate route additions.
 */
export const router = createBrowserRouter([
  {
    path: "/",
    element: <PublicLayout />,
    children: [{ index: true, element: <LandingPage /> }],
  },
  {
    element: <AuthLayout />,
    children: [
      { path: "/login", element: <LoginPage /> },
      { path: "/register", element: <RegisterPage /> },
    ],
  },
  {
    path: "/app",
    element: <DashboardLayout />,
    children: [
      { index: true, element: <DashboardHomePage /> },
      { path: "appointments", element: <AppointmentsPage /> },
      { path: "customers", element: <CustomersPage /> },
      { path: "employees", element: <EmployeesPage /> },
      { path: "services", element: <ServicesPage /> },
      { path: "analytics", element: <AnalyticsPage /> },
      { path: "settings", element: <BusinessSettingsPage /> },
    ],
  },
  { path: "*", element: <NotFoundPage /> },
]);
