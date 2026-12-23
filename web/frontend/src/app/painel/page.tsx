import { Suspense } from "react";

import { Dashboard } from "./_dashboard";

export default function Page() {
  return (
    <Suspense>
      <Dashboard />
    </Suspense>
  );
}
