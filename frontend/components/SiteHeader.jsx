import { useEffect, useRef } from "react";
import { MessageSquare, Check, PanelsTopLeft, Menu, X } from "lucide-react";
import LanguageSwitch from "./LanguageSwitch";
import { Button } from "./ui/button";

const links = [
  ["/", "Home"],
  ["/demo/submit", "Submit a complaint"],
  ["/demo/track", "Track a complaint"],
  ["/research", "Research"],
];

export function Brand() {
  return (
    <a href="/" dir="ltr" className="wordmark" aria-label="ResolveAI home">
      <span className="relative me-2 inline-flex text-primary">
        <MessageSquare size={38} fill="currentColor" strokeWidth={1.6} />
        <Check
          className="absolute start-[9px] top-[8px] text-white"
          size={20}
          strokeWidth={3.5}
        />
      </span>
      Resolve<span className="text-primary">AI</span>
    </a>
  );
}

export default function SiteHeader({ active }) {
  const menu = useRef(null);
  useEffect(() => {
    const panel = menu.current;
    const dismissOutside = (event) => {
      if (panel.open && !panel.contains(event.target)) panel.open = false;
    };
    document.addEventListener("pointerdown", dismissOutside);
    document.addEventListener("focusin", dismissOutside);
    return () => {
      document.removeEventListener("pointerdown", dismissOutside);
      document.removeEventListener("focusin", dismissOutside);
    };
  }, []);

  const items = links.map(([href, label]) => (
    <a
      key={href}
      href={href}
      aria-current={active === href ? "page" : undefined}
    >
      {label}
    </a>
  ));
  const staff = (
    <Button
      asChild
      variant="outline"
      className="min-h-10 border-border text-foreground"
    >
      <a
        href="/demo/staff"
        aria-current={active === "/demo/staff" ? "page" : undefined}
      >
        <PanelsTopLeft size={17} />
        Staff workspace
      </a>
    </Button>
  );
  return (
    <>
      <a className="skip-link" href="#main">
        Skip to content
      </a>
      <div className="masthead" role="banner">
        <div className="frame flex items-center justify-between gap-3">
          <Brand />
          <nav className="primary-links" aria-label="Main navigation">
            {items}
          </nav>
          <div className="flex items-center gap-5">
            <LanguageSwitch />
            <div className="staff-link">{staff}</div>
          </div>
          <details
            ref={menu}
            className="menu-popover"
            onKeyDown={(event) => {
              if (event.key === "Escape") {
                event.currentTarget.open = false;
                event.currentTarget.querySelector("summary").focus();
              }
            }}
          >
            <summary aria-label="Main navigation">
              <Menu />
              <X />
            </summary>
            <nav aria-label="Main navigation">
              {items}
              {staff}
            </nav>
          </details>
        </div>
      </div>
    </>
  );
}
