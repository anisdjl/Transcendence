import { Check, ChevronDown } from "lucide-react";
import { useEffect, useRef } from "react";

type DropMenuProps<Value extends string | number> = {
  value?: Value;
  title?: string;
  variant?: "default" | "export";
  options: { value: Value; name: string | number }[];
  Trigger: (value: Value) => void;
};

export default function DropMenu<Value extends string | number>({value, title, variant = "default", options, Trigger}: DropMenuProps<Value>)
{
  const detailsRef = useRef<HTMLDetailsElement>(null);
  const triggerRef = useRef<HTMLElement>(null);
  const selectedName = title ?? String(options.find((option) => option.value === value)?.name ?? value ?? "");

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

  function closeMenu() 
  {
    if (detailsRef.current) 
        detailsRef.current.open = false;
    triggerRef.current?.focus();
  }

  return (
    <div className="min-w-0">
      <details ref={detailsRef} className="group relative" onBlur={(event) => { if (event.relatedTarget && !event.currentTarget.contains(event.relatedTarget)) {event.currentTarget.open = false;
          event.currentTarget.open = false;
          }}}

        onKeyDown={(event) => {
          if (event.key === "Escape" && event.currentTarget.open) {
            event.preventDefault();
            event.stopPropagation();
            closeMenu();
          }}}>

        <summary
          ref={triggerRef}
          aria-label={selectedName}
          className={`flex cursor-pointer list-none items-center gap-2 rounded px-3 py-2 text-sm [&::-webkit-details-marker]:hidden ${
            variant === "export"
              ? "min-h-15 justify-center bg-primary leading-5 font-medium text-white focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
              : "min-h-10 justify-between border border-outline bg-surface text-ink hover:bg-subtle"
          }`}
        >
          <span>{selectedName}</span>
          <ChevronDown aria-hidden="true" className={`size-4 shrink-0 group-open:rotate-180 ${variant === "primary" ? "text-white" : "text-muted"}`} />
        </summary>

        <div className="absolute inset-x-0 top-full z-20 mt-1 rounded-md border border-outline bg-surface p-1 shadow-lg" >
          {options.map((option) => (
            <button key={option.value} type="button" className="flex w-full cursor-pointer items-center justify-between gap-2 rounded px-2 py-2 text-left text-sm text-ink hover:bg-subtle focus-visible:bg-subtle focus-visible:outline-accent aria-pressed:bg-tint aria-pressed:text-accent" 
            onClick={() => {
                Trigger(option.value);
                closeMenu();
              }}>
              {option.name}
              {option.value === value && <Check aria-hidden="true" className="size-4 shrink-0" />}
            </button>
          ))}
        </div>
      </details>
    </div>
  );
}
