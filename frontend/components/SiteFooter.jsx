import { Brand } from "./SiteHeader";
import { ArrowUpRight } from "lucide-react";
export default function SiteFooter() {
  return (
    <footer className="border-t border-border bg-white">
      <div className="frame flex flex-wrap items-center justify-between gap-5 py-7 text-sm text-muted-foreground">
        <Brand />
        <span>Independent portfolio demo · No government affiliation</span>
        <a
          href="/research"
          className="inline-flex items-center gap-1 font-bold text-primary no-underline"
        >
          NYC research
          <ArrowUpRight size={16} />
        </a>
      </div>
    </footer>
  );
}
