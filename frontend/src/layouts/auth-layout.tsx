import { Outlet } from "react-router-dom";

import { Logo } from "@/components/shared/logo";

export function AuthLayout() {
  return (
    <div className="relative flex min-h-screen flex-col overflow-hidden bg-muted/30">
      <div
        className="pointer-events-none absolute inset-0 subtle-grid opacity-50"
        aria-hidden="true"
      />
      <div
        className="pointer-events-none absolute -top-40 left-1/2 h-[32rem] w-[32rem] -translate-x-1/2 rounded-full bg-primary/15 blur-3xl"
        aria-hidden="true"
      />

      <header className="relative z-10 flex h-20 items-center justify-center">
        <Logo />
      </header>

      <main className="relative z-10 flex flex-1 items-center justify-center px-4 pb-16">
        <div className="w-full max-w-md">
          <Outlet />
        </div>
      </main>

      <footer className="relative z-10 pb-8 text-center text-xs text-muted-foreground">
        BookSync foundation build · Authentication API owned by feature/auth-business
      </footer>
    </div>
  );
}
