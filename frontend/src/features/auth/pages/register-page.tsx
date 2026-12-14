import { useState, type FormEvent } from "react";
import { AlertCircle, ArrowRight, Check } from "lucide-react";
import { Link } from "react-router-dom";

import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";

export function RegisterPage() {
  const [notice, setNotice] = useState<string | null>(null);

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setNotice(
      "This foundation build does not call an auth API. Connect POST /api/v1/auth/register and POST /api/v1/businesses from feature/auth-business.",
    );
  }

  return (
    <Card className="shadow-soft">
      <CardHeader className="space-y-1">
        <CardTitle className="text-2xl">Create your workspace</CardTitle>
        <CardDescription>
          Start managing bookings for your business in minutes.
        </CardDescription>
      </CardHeader>

      <CardContent>
        <form className="space-y-4" onSubmit={handleSubmit}>
          <div className="space-y-2">
            <Label htmlFor="business-name">Business name</Label>
            <Input
              id="business-name"
              name="businessName"
              autoComplete="organization"
              placeholder="Acme Studio"
              required
            />
          </div>

          <div className="space-y-2">
            <Label htmlFor="full-name">Your full name</Label>
            <Input
              id="full-name"
              name="fullName"
              autoComplete="name"
              placeholder="Jordan Lee"
              required
            />
          </div>

          <div className="space-y-2">
            <Label htmlFor="register-email">Work email</Label>
            <Input
              id="register-email"
              name="email"
              type="email"
              autoComplete="email"
              placeholder="you@business.com"
              required
            />
          </div>

          <div className="space-y-2">
            <Label htmlFor="register-password">Password</Label>
            <Input
              id="register-password"
              name="password"
              type="password"
              autoComplete="new-password"
              placeholder="At least 8 characters"
              minLength={8}
              required
            />
          </div>

          <label className="flex items-start gap-2 text-xs text-muted-foreground">
            <input
              type="checkbox"
              className="mt-0.5 h-4 w-4 rounded border-input text-primary focus:ring-primary"
              required
            />
            <span>
              I agree to the Terms of Service and Privacy Policy. Tenant data is isolated per
              business.
            </span>
          </label>

          <Button type="submit" className="w-full">
            Create account
            <ArrowRight className="h-4 w-4" aria-hidden="true" />
          </Button>

          {notice ? (
            <p
              className="flex items-start gap-2 rounded-lg border border-amber-200 bg-amber-50 p-3 text-xs text-amber-800"
              role="status"
            >
              <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" aria-hidden="true" />
              {notice}
            </p>
          ) : null}
        </form>
      </CardContent>

      <CardFooter className="flex-col gap-3 border-t pt-6">
        <ul className="grid w-full gap-1.5 text-xs text-muted-foreground">
          {["14-day foundation preview", "No credit card required", "Data scoped to your business"].map(
            (item) => (
              <li key={item} className="flex items-center gap-2">
                <Check className="h-3.5 w-3.5 text-emerald-600" aria-hidden="true" />
                {item}
              </li>
            ),
          )}
        </ul>
        <p className="text-sm text-muted-foreground">
          Already have an account?{" "}
          <Link className="font-medium text-primary hover:underline" to="/login">
            Sign in
          </Link>
        </p>
      </CardFooter>
    </Card>
  );
}
