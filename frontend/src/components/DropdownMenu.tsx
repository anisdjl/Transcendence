import { Check, ChevronDown } from "lucide-react";
import { useEffect, useRef } from "react";

type DropdownMenuProps<Value extends string | number> = {
  value: Value;
  options: readonly { value: Value; label: string }[];
  onChange: (value: Value) => void;
};

const focusStyle = "focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent";

export function DropdownMenu<Value extends string | number>({
  value, options, onChange,
}: DropdownMenuProps<Value>) {
  const detailsRef = useRef<HTMLDetailsElement>(null);
  const triggerRef = useRef<HTMLElement>(null);
  const selectedLabel = options.find((option) => option.value === value)?.label ?? String(value);

  useEffect(() => {
    const details = detailsRef.current;
    if (!details) return;

    const closeOnOutsideClick = (event: PointerEvent) => {
      if (details.open && event.target instanceof Node && !details.contains(event.target)) {
        details.open = false;
      }
    };

    document.addEventListener("pointerdown", closeOnOutsideClick);
    return () => document.removeEventListener("pointerdown", closeOnOutsideClick);
  }, []);

  function closeMenu() {
    if (detailsRef.current) detailsRef.current.open = false;
    triggerRef.current?.focus();
  }

  return (
    <div className="min-w-0">
      <details
        ref={detailsRef}
        className="group relative"
        onBlur={(event) => {
          if (event.relatedTarget && !event.currentTarget.contains(event.relatedTarget)) {
            event.currentTarget.open = false;
          }
        }}
        onKeyDown={(event) => {
          if (event.key === "Escape" && event.currentTarget.open) {
            event.preventDefault();
            event.stopPropagation();
            closeMenu();
          }
        }}
      >
        <summary
          ref={triggerRef}
          className={`flex min-h-10 cursor-pointer list-none items-center justify-between gap-2 rounded-md border border-outline bg-surface px-3 py-2 text-sm text-ink hover:bg-subtle [&::-webkit-details-marker]:hidden ${focusStyle}`}
        >
          <span>{selectedLabel}</span>
          <ChevronDown aria-hidden="true" className="size-4 shrink-0 text-muted group-open:rotate-180" />
        </summary>
        <div
          role="group"
          className="absolute inset-x-0 top-full z-20 mt-1 rounded-md border border-outline bg-surface p-1 shadow-lg"
        >
          {options.map((option) => (
            <button
              key={option.value}
              type="button"
              aria-pressed={option.value === value}
              className="flex w-full cursor-pointer items-center justify-between gap-2 rounded px-2 py-2 text-left text-sm text-ink hover:bg-subtle focus-visible:bg-subtle focus-visible:outline-accent aria-pressed:bg-tint aria-pressed:text-accent"
              onClick={() => {
                onChange(option.value);
                closeMenu();
              }}
            >
              {option.label}
              {option.value === value && <Check aria-hidden="true" className="size-4 shrink-0" />}
            </button>
          ))}
        </div>
      </details>
    </div>
  );
}
