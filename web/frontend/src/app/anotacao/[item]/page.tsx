import { AnnotateItem } from "./_annotate";

export default async function Page({ params }: { params: Promise<{ item: string }> }) {
  return <AnnotateItem number={Number((await params).item)} />;
}
