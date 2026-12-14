import { Link } from "react-router-dom";
import { ArrowLeft, Compass } from "lucide-react";

import { Logo } from "@/components/shared/logo";
import { buttonVariants } from "@/components/ui/button";

export function NotFoundPage() {
  return (
    <div className="relative flex min-h-screen flex-col items-center justify-center overflow-hidden bg-muted/20 px-6 text-center">
      <div className="pointer-events-none absolute inset-0 subtle-grid opacity-40" aria-hidden="true" />
      <div className="relative z-10">
        <div className="mb-8 flex justify-center">
          <Logo />
        </div>
        <span className="mx-auto flex h-14 w-14 items-center justify-center rounded-full bg-primary/10 text-primary">
          <Compass className="h-7 w-7" aria-hidden="true" />
        </span>
        <p className="mt-5 text-sm font-semibold uppercase tracking-wider text-primary">
          404
        </p>
        <h1 className="mt-2 text-3xl font-semibold tracking-tight">Page not found</h1>
        <p className="mx-auto mt-3 max-w-md text-sm text-muted-foreground">
          The page you are looking for does not exist or has moved during a feature branch
          integration.
        </p>
        <div className="mt-7 flex flex-col justify-center gap-3 sm:flex-row">
          <Link to="/" className={buttonVariants()}>
            <ArrowLeft className="h-4 w-4" aria-hidden="true" />
            Back to home
          </Link>
          <Link to="/app" className={buttonVariants({ variant: "outline" })}>
            Open dashboard
          </Link>
        </div>
      </div>
    </div>
  );
}
