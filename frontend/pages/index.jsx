import {
  FilePenLine,
  Search,
  TicketCheck,
  ListChecks,
  MapPin,
  ShieldCheck,
  ArrowRight,
} from "lucide-react";
import Page from "../components/Page";
import { Button } from "../components/ui/button";
import { Card, CardTitle, CardDescription } from "../components/ui/card";

const steps = [
  [
    FilePenLine,
    "Submit a complaint",
    "Choose a category, describe the issue and add a fictional landmark.",
    "bg-blue-50 text-primary",
    "/demo/submit",
  ],
  [
    TicketCheck,
    "Save your tracking number",
    "Keep your private number safe. You’ll need it to view your report.",
    "bg-violet-50 text-violet-600",
    "/demo/track",
  ],
  [
    ListChecks,
    "Follow the progress",
    "See team assignments and updates. Request a review if the problem remains.",
    "bg-teal-50 text-teal-700",
    "/demo/track",
  ],
];

export default function Home() {
  return (
    <Page title="ResolveAI · Complaint portal">
      <main id="main" className="landing">
        <section className="hero-band">
          <div className="frame hero-grid">
            <div className="hero-intro">
              <span className="city-label">
                <MapPin size={15} strokeWidth={2.4} />
                Lahore · Local demo
              </span>
              <h1>
                Report an issue.
                <br />
                <span className="text-primary">Track its progress.</span>
              </h1>
              <p className="intro-copy">
                Submit a complaint and follow every update, from the first
                report to resolution.
              </p>
              <div className="hero-actions flex flex-wrap gap-3">
                <Button asChild size="lg">
                  <a href="/demo/submit">
                    <FilePenLine size={20} />
                    Submit a complaint
                  </a>
                </Button>
                <Button asChild size="lg" variant="outline">
                  <a href="/demo/track">
                    <Search size={20} />
                    Track a complaint
                  </a>
                </Button>
              </div>
              <p className="privacy-line flex items-center gap-2">
                <ShieldCheck size={17} className="shrink-0" />
                Fictional reports only. Nothing is sent to an authority.
              </p>
              <a className="back-link mt-4" href="/register">
                Register as a resident
              </a>
            </div>
            <div className="city-scene" aria-hidden="true" />
          </div>
        </section>
        <section className="frame steps">
          <h2>How it works</h2>
          <div className="grid gap-5 md:grid-cols-3">
            {steps.map(([Icon, title, copy, color, href], i) => (
              <Card
                key={title}
                className="group relative gap-2 transition-colors hover:border-blue-300"
              >
                <div className="mb-3 flex items-center justify-between">
                  <span
                    className={`grid size-12 place-items-center rounded-xl ${color}`}
                  >
                    <Icon size={25} />
                  </span>
                  <span className="text-[13px] font-bold tracking-wider text-slate-500">
                    0{i + 1}
                  </span>
                </div>
                <CardTitle>
                  <a
                    href={href}
                    className="text-foreground no-underline after:absolute after:inset-0 group-hover:text-primary"
                  >
                    {title}
                  </a>
                </CardTitle>
                <CardDescription>{copy}</CardDescription>
              </Card>
            ))}
          </div>
          <aside className="demo-note">
            <ShieldCheck size={22} />
            <p>
              Use fictional details only. Do not enter personal information or
              report emergencies here.
            </p>
            <a href="/demo/staff">
              Open staff workspace
              <ArrowRight size={16} />
            </a>
          </aside>
        </section>
      </main>
    </Page>
  );
}
