import { clsx } from "../../lib/utils/clsx";

export function Card({ className, children, ...props }) {
  return (
    <section
      className={clsx("rounded-xl border border-border bg-panel p-5 shadow-panel", className)}
      {...props}
    >
      {children}
    </section>
  );
}
