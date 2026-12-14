import {
  BarChart3,
  Bell,
  CalendarDays,
  ExternalLink,
  LayoutDashboard,
  LifeBuoy,
  Scissors,
  Settings,
  Users,
  UserRound,
} from "lucide-react";
import { Link, NavLink, Outlet } from "react-router-dom";

import { Logo } from "@/components/shared/logo";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

const navigation = [
  { to: "/app", label: "Overview", icon: LayoutDashboard, end: true },
  { to: "/app/appointments", label: "Appointments", icon: CalendarDays },
  { to: "/app/customers", label: "Customers", icon: UserRound },
  { to: "/app/employees", label: "Employees", icon: Users },
  { to: "/app/services", label: "Services", icon: Scissors },
  { to: "/app/analytics", label: "Analytics", icon: BarChart3 },
  { to: "/app/settings", label: "Settings", icon: Settings },
];

function navLinkClass({ isActive }: { isActive: boolean }): string {
  return cn(
    "flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition-colors",
    isActive
      ? "bg-primary/10 text-primary"
      : "text-muted-foreground hover:bg-muted hover:text-foreground",
  );
}

function NavigationLinks() {
  return (
    <nav className="space-y-1" aria-label="Main navigation">
      {navigation.map(({ to, label, icon: Icon, end }) => (
        <NavLink key={to} to={to} end={end} className={navLinkClass}>
          <Icon className="h-4 w-4" aria-hidden="true" />
          {label}
        </NavLink>
      ))}
    </nav>
  );
}

export function DashboardLayout() {
  return (
    <div className="min-h-screen bg-muted/20">
      <aside className="fixed inset-y-0 left-0 z-40 hidden w-64 flex-col border-r bg-background lg:flex">
        <div className="flex h-16 items-center border-b px-5">
          <Logo to="/app" />
        </div>

        <div className="flex flex-1 flex-col gap-6 overflow-y-auto p-4">
          <div className="rounded-xl border bg-muted/40 p-3">
            <div className="flex items-center gap-3">
              <span className="flex h-9 w-9 items-center justify-center rounded-lg bg-gradient-to-br from-indigo-500 to-violet-600 text-xs font-semibold text-white">
                AB
              </span>
              <div className="min-w-0">
                <p className="truncate text-sm font-medium">Acme Studio</p>
                <p className="text-xs text-muted-foreground">Demo workspace</p>
              </div>
            </div>
            <Badge variant="secondary" className="mt-3 w-full justify-center">
              Foundation preview
            </Badge>
          </div>

          <NavigationLinks />
        </div>

        <div className="border-t p-4">
          <Link
            to="/"
            className="flex items-center gap-2 rounded-lg px-3 py-2 text-sm text-muted-foreground hover:bg-muted hover:text-foreground"
          >
            <ExternalLink className="h-4 w-4" aria-hidden="true" />
            View public site
          </Link>
        </div>
      </aside>

      <div className="lg:pl-64">
        <header className="sticky top-0 z-30 flex h-16 items-center justify-between gap-4 border-b bg-background/90 px-4 backdrop-blur sm:px-6 lg:px-8">
          <div className="lg:hidden">
            <Logo to="/app" showWordmark={false} />
          </div>
          <div className="hidden items-center gap-2 text-sm text-muted-foreground lg:flex">
            <CalendarDays className="h-4 w-4" aria-hidden="true" />
            Thursday, December 14
            <Badge variant="outline" className="ml-2">
              UTC
            </Badge>
          </div>

          <div className="flex items-center gap-1">
            <Button variant="ghost" size="icon" aria-label="Help and documentation">
              <LifeBuoy className="h-4 w-4" aria-hidden="true" />
            </Button>
            <Button variant="ghost" size="icon" aria-label="Notifications">
              <Bell className="h-4 w-4" aria-hidden="true" />
            </Button>
            <div className="ml-2 flex h-9 w-9 items-center justify-center rounded-full bg-secondary text-xs font-semibold text-secondary-foreground">
              TL
            </div>
          </div>
        </header>

        <nav
          className="flex gap-1 overflow-x-auto border-b bg-background px-3 py-2 lg:hidden"
          aria-label="Mobile navigation"
        >
          {navigation.map(({ to, label, icon: Icon, end }) => (
            <NavLink
              key={to}
              to={to}
              end={end}
              className={({ isActive }) =>
                cn(
                  "flex shrink-0 items-center gap-2 rounded-lg px-3 py-1.5 text-sm",
                  isActive ? "bg-primary/10 text-primary" : "text-muted-foreground",
                )
              }
            >
              <Icon className="h-4 w-4" aria-hidden="true" />
              {label}
            </NavLink>
          ))}
        </nav>

        <main className="px-4 py-6 sm:px-6 lg:px-8">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
