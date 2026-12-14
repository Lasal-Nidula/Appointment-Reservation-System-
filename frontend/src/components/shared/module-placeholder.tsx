import { CheckCircle2, Construction } from "lucide-react";

import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

interface ModulePlaceholderProps {
  title: string;
  description: string;
  owner: string;
  branch: string;
  feature: string;
  items: string[];
}

/**
 * Foundation placeholder used until a module owner ships its interface.
 * Student 5 replaces these with production screens during feature development.
 */
export function ModulePlaceholder({
  title,
  description,
  owner,
  branch,
  feature,
  items,
}: ModulePlaceholderProps) {
  return (
    <div className="space-y-6">
      <div>
        <div className="mb-2 flex items-center gap-2">
          <Badge variant="secondary">
            <Construction className="mr-1 h-3 w-3" aria-hidden="true" />
            Foundation placeholder
          </Badge>
          <Badge variant="outline">{owner}</Badge>
        </div>
        <h1 className="text-2xl font-semibold tracking-tight">{title}</h1>
        <p className="mt-1 max-w-2xl text-sm text-muted-foreground">{description}</p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Module contract ready</CardTitle>
          <CardDescription>
            The route, folder ownership and API directory exist. Branch{" "}
            <code className="rounded bg-muted px-1.5 py-0.5 text-xs">{branch}</code> owns this
            feature.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <ul className="grid gap-3 sm:grid-cols-2">
            {items.map((item) => (
              <li key={item} className="flex items-start gap-2 text-sm">
                <CheckCircle2
                  className="mt-0.5 h-4 w-4 shrink-0 text-primary"
                  aria-hidden="true"
                />
                <span>{item}</span>
              </li>
            ))}
          </ul>
        </CardContent>
      </Card>

      <div className="rounded-xl border border-dashed bg-muted/30 p-6 text-sm text-muted-foreground">
        Implement this module in{" "}
        <code className="rounded bg-background px-1.5 py-0.5 text-xs">
          src/features/{feature}
        </code>{" "}
        and wire the documented REST contract from{" "}
        <code className="rounded bg-background px-1.5 py-0.5 text-xs">/api/v1</code>. Do not edit
        shared providers or the router without team agreement.
      </div>
    </div>
  );
}
