import { clsx } from "../../lib/utils/clsx";

const variants = {
  primary: "bg-accent text-white hover:brightness-110",
  ghost: "border border-border bg-surface text-text hover:bg-panel",
};

export function Button({ type = "button", variant = "primary", className, children, ...props }) {
  return (
    <button
      type={type}
      className={clsx(
        "inline-flex items-center justify-center rounded-md px-3 py-2 text-sm font-medium transition",
        variants[variant],
        className
      )}
      {...props}
    >
      {children}
    </button>
  );
}
