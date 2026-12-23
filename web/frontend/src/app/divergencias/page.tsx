import { Suspense } from "react";

import { Divergences } from "./_divergences";

export default function Page() {
  return (
    <Suspense>
      <Divergences />
    </Suspense>
  );
}
