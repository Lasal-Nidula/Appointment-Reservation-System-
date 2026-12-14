import {
  ArrowRight,
  BarChart3,
  CalendarDays,
  CheckCircle2,
  CircleDashed,
  DollarSign,
  RefreshCw,
  Scissors,
  ServerCog,
  UserPlus,
  Users,
} from "lucide-react";
import { Link } from "react-router-dom";

import { PageHeader } from "@/components/shared/page-header";
import { StatCard } from "@/components/shared/stat-card";
import { Badge } from "@/components/ui/badge";
import { Button, buttonVariants } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { useHealth } from "@/hooks/use-health";
import { env } from "@/lib/env";
import { formatMoney } from "@/lib/format";
import { cn } from "@/lib/utils";

const checklist = [
  {
    label: "Create your business profile",
    detail: "Student 2 · feature/auth-business",
    to: "/app/settings",
    done: false,
  },
  {
    label: "Add your first employee",
    detail: "Student 3 · feature/employee-services",
    to: "/app/employees",
    done: false,
  },
  {
    label: "Publish your service catalogue",
    detail: "Student 3 · feature/employee-services",
    to: "/app/services",
    done: false,
  },
  {
    label: "Connect appointment booking",
    detail: "Student 4 · feature/appointments",
    to: "/app/appointments",
    done: false,
  },
];

export function DashboardHomePage() {
  const health = useHealth();
  const databaseConnected = health.data?.database === "connected";

  return (
    <div className="space-y-6">
      <PageHeader
        title="Good afternoon, Team Lead"
        description="Here is the foundation workspace. Modules populate this dashboard as their owners merge feature branches."
        action={
          <Link to="/app/appointments" className={buttonVariants({ size: "default" })}>
            <CalendarDays className="h-4 w-4" aria-hidden="true" />
            New appointment
          </Link>
        }
      />

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard label="Today's appointments" value="0" hint="No bookings yet" icon={CalendarDays} />
        <StatCard label="Revenue today" value={formatMoney(0)} hint="All services" icon={DollarSign} />
        <StatCard label="Active employees" value="0" hint="Invite your team" icon={Users} />
        <StatCard label="Active services" value="0" hint="Add your catalogue" icon={Scissors} />
      </div>

      <div className="grid gap-6 lg:grid-cols-[1.6fr_1fr]">
        <Card>
          <CardHeader className="flex-row items-center justify-between space-y-0">
            <div>
              <CardTitle>Today&apos;s schedule</CardTitle>
              <CardDescription>Appointments ordered by start time.</CardDescription>
            </div>
            <Badge variant="outline">UTC</Badge>
          </CardHeader>
          <CardContent>
            <div className="flex flex-col items-center justify-center rounded-xl border border-dashed bg-muted/20 px-6 py-12 text-center">
              <span className="flex h-12 w-12 items-center justify-center rounded-full bg-primary/10 text-primary">
                <CalendarDays className="h-6 w-6" aria-hidden="true" />
              </span>
              <h3 className="mt-4 text-base font-semibold">No appointments scheduled</h3>
              <p className="mt-1 max-w-sm text-sm text-muted-foreground">
                Appointment creation is owned by Student 4. The calendar and scheduling API will
                appear here after that module is integrated.
              </p>
              <Link
                to="/app/appointments"
                className={buttonVariants({ variant: "outline", size: "sm", className: "mt-4" })}
              >
                Open appointments
                <ArrowRight className="h-4 w-4" aria-hidden="true" />
              </Link>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Workspace readiness</CardTitle>
            <CardDescription>Foundation services and module handoffs.</CardDescription>
          </CardHeader>
          <CardContent className="space-y-5">
            <div className="rounded-lg border bg-muted/20 p-3">
              <div className="flex items-center justify-between gap-3">
                <div className="flex items-center gap-2">
                  <ServerCog className="h-4 w-4 text-muted-foreground" aria-hidden="true" />
                  <span className="text-sm font-medium">API health</span>
                </div>
                <Badge variant={databaseConnected ? "success" : "warning"}>
                  {health.isPending
                    ? "Checking"
                    : databaseConnected
                      ? "Connected"
                      : "Unavailable"}
                </Badge>
              </div>
              <p className="mt-2 text-xs text-muted-foreground">
                {health.isError
                  ? `No response from ${env.apiBaseUrl}. Start the backend with Docker Compose.`
                  : health.data
                    ? `${health.data.service} · database ${health.data.database}`
                    : "Pinging /api/v1/health…"}
              </p>
              <Button
                type="button"
                variant="ghost"
                size="sm"
                className="mt-1 h-8 px-2"
                onClick={() => void health.refetch()}
                disabled={health.isFetching}
              >
                <RefreshCw
                  className={cn("h-3.5 w-3.5", health.isFetching && "animate-spin")}
                  aria-hidden="true"
                />
                Refresh status
              </Button>
            </div>

            <ul className="space-y-3">
              {checklist.map((item) => (
                <li key={item.label}>
                  <Link
                    to={item.to}
                    className="flex items-start gap-3 rounded-lg p-2 transition-colors hover:bg-muted"
                  >
                    {item.done ? (
                      <CheckCircle2
                        className="mt-0.5 h-4 w-4 shrink-0 text-emerald-600"
                        aria-hidden="true"
                      />
                    ) : (
                      <CircleDashed
                        className="mt-0.5 h-4 w-4 shrink-0 text-muted-foreground"
                        aria-hidden="true"
                      />
                    )}
                    <span>
                      <span className="block text-sm font-medium">{item.label}</span>
                      <span className="block text-xs text-muted-foreground">{item.detail}</span>
                    </span>
                  </Link>
                </li>
              ))}
            </ul>
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Quick actions</CardTitle>
          <CardDescription>Jump straight into a module workspace.</CardDescription>
        </CardHeader>
        <CardContent className="grid gap-3 sm:grid-cols-3">
          {[
            {
              to: "/app/employees",
              icon: UserPlus,
              title: "Invite employee",
              description: "Set roles and working hours.",
            },
            {
              to: "/app/services",
              icon: Scissors,
              title: "Add a service",
              description: "Duration, price and assignment.",
            },
            {
              to: "/app/analytics",
              icon: BarChart3,
              title: "View analytics",
              description: "Revenue and utilisation reports.",
            },
          ].map(({ to, icon: Icon, title, description }) => (
            <Link
              key={to}
              to={to}
              className="group rounded-xl border p-4 transition-colors hover:border-primary/30 hover:bg-primary/[0.03]"
            >
              <Icon className="h-5 w-5 text-primary" aria-hidden="true" />
              <p className="mt-3 text-sm font-medium">
                {title}
                <ArrowRight
                  className="ml-1 inline h-3.5 w-3.5 opacity-0 transition-opacity group-hover:opacity-100"
                  aria-hidden="true"
                />
              </p>
              <p className="mt-1 text-xs text-muted-foreground">{description}</p>
            </Link>
          ))}
        </CardContent>
      </Card>
    </div>
  );
}
