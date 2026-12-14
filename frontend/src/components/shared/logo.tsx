import { CalendarCheck2 } from "lucide-react";
import { Link } from "react-router-dom";

import { cn } from "@/lib/utils";

interface LogoProps {
  className?: string;
  to?: string;
  showWordmark?: boolean;
}

export function Logo({ className, to = "/", showWordmark = true }: LogoProps) {
  return (
    <Link
      to={to}
      className={cn("inline-flex items-center gap-2.5", className)}
      aria-label="BookSync home"
    >
      <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-indigo-500 to-violet-600 text-white shadow-sm">
        <CalendarCheck2 className="h-5 w-5" aria-hidden="true" />
      </span>
      {showWordmark ? (
        <span className="text-lg font-semibold tracking-tight">
          Book<span className="text-primary">Sync</span>
        </span>
      ) : null}
    </Link>
  );
}
