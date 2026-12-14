import {
  ArrowRight,
  BarChart3,
  CalendarDays,
  Check,
  Clock,
  Mail,
  ShieldCheck,
  Sparkles,
  Users,
  Zap,
} from "lucide-react";
import { Link } from "react-router-dom";

import { Badge } from "@/components/ui/badge";
import { buttonVariants } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { cn } from "@/lib/utils";

const schedule = [
  {
    time: "09:00",
    customer: "Avery Johnson",
    service: "Haircut & style",
    employee: "Mia",
    status: "Confirmed",
    accent: "bg-indigo-500",
  },
  {
    time: "10:30",
    customer: "Noah Williams",
    service: "Consultation",
    employee: "Ravi",
    status: "Confirmed",
    accent: "bg-emerald-500",
  },
  {
    time: "13:00",
    customer: "Sofia Martinez",
    service: "Color treatment",
    employee: "Mia",
    status: "Pending",
    accent: "bg-amber-500",
  },
];

const features = [
  {
    icon: CalendarDays,
    title: "Conflict-free scheduling",
    description:
      "Availability checks, timezone-safe slots and a booking guard designed for concurrent requests.",
  },
  {
    icon: Users,
    title: "Employees & services",
    description:
      "Working hours, leave, service durations, pricing and employee-service assignments in one place.",
  },
  {
    icon: ShieldCheck,
    title: "Multi-tenant by design",
    description:
      "Every business record is isolated with business_id scoping and enforced at the repository layer.",
  },
  {
    icon: Mail,
    title: "Automated reminders",
    description:
      "Celery and Redis infrastructure ready for reminder jobs, retries and delivery auditing.",
  },
  {
    icon: BarChart3,
    title: "Revenue insight",
    description:
      "Appointment and revenue read models give owners a clear view of utilisation and growth.",
  },
  {
    icon: Zap,
    title: "Built to scale",
    description:
      "FastAPI, MongoDB, Redis and a modular monolith that keeps five teams shipping independently.",
  },
];

const steps = [
  {
    step: "01",
    title: "Create your business",
    description:
      "Register your workspace, set the timezone, currency and booking rules for your business.",
  },
  {
    step: "02",
    title: "Add your team & services",
    description:
      "Define employees, weekly availability, services, durations and prices in a few minutes.",
  },
  {
    step: "03",
    title: "Take bookings",
    description:
      "Manage appointments, customers and reminders from one dashboard without double bookings.",
  },
];

export function LandingPage() {
  return (
    <>
      <section className="relative overflow-hidden border-b">
        <div className="pointer-events-none absolute inset-0 subtle-grid opacity-40" aria-hidden="true" />
        <div
          className="pointer-events-none absolute -top-32 right-0 h-[28rem] w-[28rem] rounded-full bg-indigo-200/50 blur-3xl"
          aria-hidden="true"
        />
        <div className="page-shell relative grid gap-14 py-20 lg:grid-cols-[1.05fr_0.95fr] lg:items-center lg:py-28">
          <div className="animate-fade-in-up">
            <Badge className="mb-5 gap-1.5 px-3 py-1">
              <Sparkles className="h-3.5 w-3.5" aria-hidden="true" />
              Multi-tenant scheduling for modern service businesses
            </Badge>

            <h1 className="text-balance text-4xl font-bold tracking-tight sm:text-5xl lg:text-[3.4rem] lg:leading-[1.08]">
              Scheduling that keeps your business{" "}
              <span className="bg-gradient-to-r from-indigo-600 to-violet-500 bg-clip-text text-transparent">
                in sync.
              </span>
            </h1>

            <p className="mt-5 max-w-xl text-lg leading-relaxed text-muted-foreground">
              BookSync brings appointments, customers, employees and services together for
              salons, clinics, consultants and professional teams — without double bookings
              or timezone guesswork.
            </p>

            <div className="mt-8 flex flex-col gap-3 sm:flex-row">
              <Link to="/register" className={buttonVariants({ size: "lg" })}>
                Start your workspace
                <ArrowRight className="h-4 w-4" aria-hidden="true" />
              </Link>
              <Link
                to="/login"
                className={buttonVariants({ size: "lg", variant: "outline" })}
              >
                Sign in to dashboard
              </Link>
            </div>

            <ul className="mt-8 flex flex-wrap gap-x-6 gap-y-2 text-sm text-muted-foreground">
              {[
                "Tenant-isolated data",
                "Concurrency-safe bookings",
                "Ready for Railway",
              ].map((item) => (
                <li key={item} className="flex items-center gap-1.5">
                  <Check className="h-4 w-4 text-emerald-600" aria-hidden="true" />
                  {item}
                </li>
              ))}
            </ul>
          </div>

          <div className="relative mx-auto w-full max-w-md lg:max-w-none">
            <div
              className="absolute -inset-4 rounded-[2rem] bg-gradient-to-tr from-indigo-200/70 via-violet-100/60 to-transparent blur-2xl"
              aria-hidden="true"
            />
            <Card className="relative overflow-hidden shadow-soft">
              <CardHeader className="flex-row items-center justify-between space-y-0 border-b bg-muted/20 px-5 py-4">
                <div>
                  <p className="text-xs font-medium uppercase tracking-wide text-muted-foreground">
                    Thursday, Dec 14
                  </p>
                  <CardTitle className="mt-1">Today&apos;s schedule</CardTitle>
                </div>
                <Badge variant="success" className="gap-1">
                  <span className="h-1.5 w-1.5 rounded-full bg-emerald-600" />
                  Live
                </Badge>
              </CardHeader>
              <CardContent className="space-y-4 p-5">
                {schedule.map((item) => (
                  <div key={item.time} className="flex items-start gap-3">
                    <div className="w-12 pt-0.5 text-sm font-semibold tabular-nums text-muted-foreground">
                      {item.time}
                    </div>
                    <div className="relative flex-1 rounded-lg border bg-background p-3">
                      <span
                        className={cn(
                          "absolute inset-y-3 left-0 w-1 rounded-full",
                          item.accent,
                        )}
                        aria-hidden="true"
                      />
                      <div className="pl-2">
                        <div className="flex items-start justify-between gap-2">
                          <p className="text-sm font-medium">{item.customer}</p>
                          <span className="text-[11px] font-medium text-muted-foreground">
                            {item.status}
                          </span>
                        </div>
                        <p className="mt-0.5 text-xs text-muted-foreground">
                          {item.service} · {item.employee}
                        </p>
                      </div>
                    </div>
                  </div>
                ))}
                <div className="flex items-center justify-between rounded-lg bg-muted/50 px-3 py-2 text-xs text-muted-foreground">
                  <span className="flex items-center gap-1.5">
                    <Clock className="h-3.5 w-3.5" aria-hidden="true" />
                    Next available slot · 15:30
                  </span>
                  <span className="font-medium text-primary">8 bookings</span>
                </div>
              </CardContent>
            </Card>

            <div className="absolute -bottom-6 -left-4 hidden items-center gap-2.5 rounded-xl border bg-background p-3.5 shadow-lg sm:flex">
              <span className="flex h-9 w-9 items-center justify-center rounded-full bg-emerald-100 text-emerald-700">
                <ShieldCheck className="h-4 w-4" aria-hidden="true" />
              </span>
              <div>
                <p className="text-xs font-semibold">Double-booking protected</p>
                <p className="text-[11px] text-muted-foreground">
                  Transaction + slot guard
                </p>
              </div>
            </div>
          </div>
        </div>
      </section>

      <section className="border-b bg-muted/20">
        <div className="page-shell grid gap-6 py-8 sm:grid-cols-3">
          {[
            { value: "5", label: "independent feature modules" },
            { value: "100%", label: "tenant-scoped persistence" },
            { value: "UTC", label: "normalized instants, local display" },
          ].map((stat) => (
            <div key={stat.label} className="text-center">
              <p className="text-2xl font-semibold tracking-tight text-primary">
                {stat.value}
              </p>
              <p className="mt-1 text-sm text-muted-foreground">{stat.label}</p>
            </div>
          ))}
        </div>
      </section>

      <section id="features" className="scroll-mt-20 py-20 lg:py-24">
        <div className="page-shell">
          <div className="mx-auto max-w-2xl text-center">
            <Badge variant="secondary">Everything in sync</Badge>
            <h2 className="mt-4 text-3xl font-semibold tracking-tight sm:text-4xl">
              One platform for the whole booking journey
            </h2>
            <p className="mt-3 text-muted-foreground">
              Purpose-built modules keep responsibilities clear while giving your team a
              single operational view.
            </p>
          </div>

          <div className="mt-12 grid gap-5 md:grid-cols-2 lg:grid-cols-3">
            {features.map(({ icon: Icon, title, description }) => (
              <Card key={title} className="transition-shadow hover:shadow-soft">
                <CardContent className="p-6">
                  <span className="mb-4 flex h-10 w-10 items-center justify-center rounded-lg bg-primary/10 text-primary">
                    <Icon className="h-5 w-5" aria-hidden="true" />
                  </span>
                  <h3 className="text-base font-semibold">{title}</h3>
                  <p className="mt-2 text-sm leading-relaxed text-muted-foreground">
                    {description}
                  </p>
                </CardContent>
              </Card>
            ))}
          </div>
        </div>
      </section>

      <section id="how-it-works" className="scroll-mt-20 border-y bg-muted/20 py-20 lg:py-24">
        <div className="page-shell">
          <div className="mx-auto max-w-2xl text-center">
            <Badge variant="secondary">How it works</Badge>
            <h2 className="mt-4 text-3xl font-semibold tracking-tight sm:text-4xl">
              From setup to first booking
            </h2>
            <p className="mt-3 text-muted-foreground">
              Get your workspace ready in three clear steps.
            </p>
          </div>

          <div className="mt-12 grid gap-6 md:grid-cols-3">
            {steps.map((step) => (
              <Card key={step.step} className="bg-background">
                <CardContent className="p-6">
                  <span className="text-sm font-semibold text-primary">{step.step}</span>
                  <h3 className="mt-3 text-lg font-semibold">{step.title}</h3>
                  <p className="mt-2 text-sm leading-relaxed text-muted-foreground">
                    {step.description}
                  </p>
                </CardContent>
              </Card>
            ))}
          </div>
        </div>
      </section>

      <section id="for-teams" className="scroll-mt-20 py-20 lg:py-24">
        <div className="page-shell">
          <div className="overflow-hidden rounded-2xl bg-gradient-to-br from-indigo-600 via-indigo-600 to-violet-600 px-6 py-14 text-center text-white shadow-soft sm:px-12">
            <Badge className="bg-white/15 text-white hover:bg-white/20">Built for teams</Badge>
            <h2 className="mx-auto mt-5 max-w-2xl text-3xl font-semibold tracking-tight sm:text-4xl">
              Five modules. One synchronized product.
            </h2>
            <p className="mx-auto mt-4 max-w-xl text-indigo-100">
              BookSync&apos;s foundation is designed for a five-student team: a modular
              monolith backend, a feature-sliced React frontend and clean API contracts.
            </p>
            <div className="mt-8 flex flex-col justify-center gap-3 sm:flex-row">
              <Link
                to="/register"
                className={buttonVariants({
                  size: "lg",
                  className: "bg-white text-indigo-700 hover:bg-indigo-50",
                })}
              >
                Create your workspace
                <ArrowRight className="h-4 w-4" aria-hidden="true" />
              </Link>
              <Link
                to="/login"
                className={buttonVariants({
                  size: "lg",
                  variant: "outline",
                  className: "border-white/30 bg-transparent text-white hover:bg-white/10",
                })}
              >
                Explore the dashboard
              </Link>
            </div>
          </div>
        </div>
      </section>
    </>
  );
}
