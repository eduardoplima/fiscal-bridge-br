"use client";

import { useRef } from "react";

import type { Span } from "@/schemas/annotation";

/** Characters between the start of the text and a point of the browser's selection. */
function offsetIn(root: HTMLElement, node: Node, offset: number): number {
  const range = document.createRange();
  range.selectNodeContents(root);
  if (!root.contains(node)) {
    return root.compareDocumentPosition(node) & Node.DOCUMENT_POSITION_PRECEDING
      ? 0
      : range.toString().length;
  }
  range.setEnd(node, offset);
  return range.toString().length;
}

/** Dragging almost always catches a space at the ends. */
function trim(text: string, start: number, end: number): Span {
  while (start < end && /\s/.test(text[start])) start += 1;
  while (end > start && /\s/.test(text[end - 1])) end -= 1;
  return { start, end };
}

/** The text of the item. Selecting marks a passage, and clicking a marked passage removes it. */
export function TextCanvas({
  text,
  spans,
  enabled,
  onChange,
}: {
  text: string;
  spans: Span[];
  enabled: boolean;
  onChange: (spans: Span[]) => void;
}) {
  const root = useRef<HTMLParagraphElement>(null);

  function mark() {
    const selection = window.getSelection();
    if (!enabled || !root.current || !selection?.anchorNode || !selection.focusNode) return;
    if (selection.isCollapsed) return;
    const a = offsetIn(root.current, selection.anchorNode, selection.anchorOffset);
    const b = offsetIn(root.current, selection.focusNode, selection.focusOffset);
    const span = trim(text, Math.min(a, b), Math.max(a, b));
    selection.removeAllRanges();
    if (span.end <= span.start) return;
    if (spans.some((s) => span.start < s.end && span.end > s.start)) return;
    onChange([...spans, span].sort((x, y) => x.start - y.start));
  }

  const pieces: React.ReactNode[] = [];
  let at = 0;
  for (const s of enabled ? spans : []) {
    pieces.push(text.slice(at, s.start));
    pieces.push(
      <mark
        key={s.start}
        title="Clique para remover"
        className="cursor-pointer rounded-sm bg-amber-200 text-amber-950 ring-2 ring-amber-400/60 dark:bg-amber-900 dark:text-amber-50"
        onClick={() => {
          if (window.getSelection()?.isCollapsed !== false) onChange(spans.filter((x) => x !== s));
        }}
      >
        {text.slice(s.start, s.end)}
      </mark>,
    );
    at = s.end;
  }
  pieces.push(text.slice(at));

  return (
    <p
      ref={root}
      data-testid="text"
      onMouseUp={mark}
      className="rounded-md border bg-card p-6 text-lg leading-relaxed break-words whitespace-pre-wrap select-text"
    >
      {pieces}
    </p>
  );
}
