import { clsx } from "../../lib/utils/clsx";

export function Input({ className, ...props }) {
  return (
    <input
      className={clsx(
        "w-full rounded-md border border-border bg-surface px-3 py-2 text-sm text-text outline-none ring-0 transition placeholder:text-muted focus:border-accent",
        className
      )}
      {...props}
    />
  );
}
