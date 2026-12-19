import { Search, ListChecks } from "lucide-react";
import { Button } from "../../components/ui/button";
import Page from "../../components/Page";

export default function TrackComplaint() {
  return (
    <Page title="Track a complaint · ResolveAI">
      <main id="main">
        <div className="wrap page-wrap">
          <a className="back-link" href="/">
            ← Back to overview
          </a>
          <div className="page-heading">
            <p className="eyebrow">RESIDENT SERVICES / TRACKING</p>
            <h1>Track a complaint</h1>
            <p>Pick up where you left off with your private tracking number.</p>
          </div>
          <div className="tracking-layout">
            <section className="surface tracking-search">
              <span aria-hidden="true" className="section-icon">
                <Search size={22} />
              </span>
              <h2>Find your report</h2>
              <p>
                Enter the number you received when you submitted your report.
              </p>
              <form id="track-form">
                <label>
                  Tracking number
                  <input
                    aria-describedby="tracking-help"
                    autoComplete="off"
                    dir="ltr"
                    id="tracking"
                    pattern={String.raw`\s*[Dd][Ee][Mm][Oo]-[A-Fa-f0-9]{24}\s*`}
                    placeholder="DEMO-…"
                    required
                    spellCheck="false"
                  />
                </label>
                <Button type="submit">
                  Check status <span aria-hidden="true">→</span>
                </Button>
              </form>
              <p className="field-hint" id="tracking-help">
                Lowercase letters and copied spaces are accepted.
              </p>
              <p className="error-message" id="demo-error" role="alert"></p>
              <div className="privacy-note">
                <strong>Your number is your access code.</strong>
                <p>
                  Anyone with it can view your report and public updates. Keep
                  it private. There is no public complaint directory.
                </p>
              </div>
            </section>
            <section
              aria-live="polite"
              className="surface tracking-detail"
              id="tracking-result"
            >
              <div className="empty-state">
                <span aria-hidden="true" className="empty-icon">
                  <ListChecks size={30} />
                </span>
                <p className="eyebrow">YOUR COMPLAINT JOURNEY</p>
                <h2>Let’s find your report.</h2>
                <p>
                  Your status, assigned team and full update history will appear
                  here.
                </p>
              </div>
            </section>
          </div>
          <div className="tracking-bottom">
            <p>Need to report something new?</p>
            <a href="/demo/submit">Submit a fictional complaint →</a>
          </div>
        </div>
      </main>
    </Page>
  );
}
