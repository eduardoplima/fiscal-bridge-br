import { Suspense } from "react";

import { Dictionary } from "./_dictionary";

export default function Page() {
  return (
    <Suspense>
      <Dictionary />
    </Suspense>
  );
}
