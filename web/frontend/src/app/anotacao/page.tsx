import { Suspense } from "react";

import { AnnotationQueue } from "./_queue";

export default function Page() {
  return (
    <Suspense>
      <AnnotationQueue />
    </Suspense>
  );
}
