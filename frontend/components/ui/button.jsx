// Adapted from shadcn/ui, New York button (MIT).
import { Slot } from "@radix-ui/react-slot";
import { cva } from "class-variance-authority";
import { cn } from "@/lib/utils";

const buttonVariants = cva(
  "inline-flex items-center justify-center gap-2.5 rounded-[10px] font-bold no-underline transition-colors disabled:pointer-events-none disabled:opacity-50 [&_svg]:shrink-0",
  {
    variants: {
      variant: {
        default:
          "bg-primary text-white shadow-[0_5px_14px_#2458e029] hover:bg-blue-800",
        outline:
          "border border-[#b8caed] bg-white text-[#183669] hover:bg-blue-50",
      },
      size: {
        default: "min-h-11 px-4 py-2 text-sm",
        lg: "min-h-[54px] px-6 py-3 text-[15px]",
      },
    },
    defaultVariants: { variant: "default", size: "default" },
  },
);

function Button({ className, variant, size, asChild = false, ...props }) {
  const Comp = asChild ? Slot : "button";
  return (
    <Comp
      data-slot="button"
      className={cn(buttonVariants({ variant, size, className }))}
      {...props}
    />
  );
}

export { Button, buttonVariants };
