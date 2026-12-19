import { FilePenLine } from "lucide-react";
import { Button } from "../../components/ui/button";
import Page from "../../components/Page";

export default function SubmitComplaint() {
  return (
    <Page title="Submit a complaint · ResolveAI">
      <main id="main">
        <div className="wrap page-wrap">
          <a className="back-link" href="/">
            ← Back to overview
          </a>
          <div className="page-heading">
            <p className="eyebrow">RESIDENT SERVICES / NEW REPORT</p>
            <h1>Submit a complaint</h1>
            <p>
              A clear description helps demo staff understand what needs
              attention.
            </p>
          </div>
          <div className="demo-notice">
            <span aria-hidden="true" className="notice-icon">
              i
            </span>
            <p>
              <strong>A safe space to try it.</strong> Use fictional details
              only. Complaints stay in this local demo and are not sent to an
              authority. No emergencies or personal information.
            </p>
          </div>
          <p className="error-message" id="demo-error" role="alert"></p>
          <div className="content-grid">
            <section
              aria-labelledby="submit-heading"
              className="surface form-surface"
            >
              <div className="card-heading">
                <span aria-hidden="true" className="section-icon">
                  <FilePenLine size={22} />
                </span>
                <div>
                  <h2 id="submit-heading">Complaint details</h2>
                  <p>Fields marked * are required.</p>
                </div>
              </div>
              <form id="complaint-form">
                <label>
                  Complaint category *
                  <select id="category" required>
                    <option value="Non Collection of Waste">
                      Waste not collected (Lahore demo)
                    </option>
                    <option>Pothole</option>
                    <option>Street lighting</option>
                    <option>Other</option>
                  </select>
                </label>
                <fieldset className="location-context" id="lahore-context">
                  <legend>Lahore pilot · fictional service area</legend>
                  <div className="two-fields">
                    <label>
                      City
                      <input readOnly defaultValue="Lahore" />
                    </label>
                    <label>
                      Demo area
                      <input
                        readOnly
                        defaultValue="Fictional Lahore Demo Area"
                      />
                    </label>
                  </div>
                  <p>
                    Household waste not collected. No real team is contacted.
                  </p>
                </fieldset>
                <label>
                  Short title *
                  <input
                    dir="auto"
                    id="title"
                    maxLength="120"
                    minLength="5"
                    placeholder="e.g. Fictional missed waste collection"
                    required
                  />
                  <span className="field-hint">
                    Give your report a short, descriptive title.
                  </span>
                </label>
                <label>
                  Description *
                  <textarea
                    dir="auto"
                    id="description"
                    maxLength="3000"
                    minLength="20"
                    placeholder="Describe the fictional issue and what demo staff should know…"
                    required
                  ></textarea>
                  <span className="field-hint">
                    20–3,000 characters. Do not include personal details.
                  </span>
                </label>
                <label>
                  Fictional landmark <span className="optional">Optional</span>
                  <input
                    dir="auto"
                    id="location"
                    maxLength="160"
                    placeholder="e.g. Imaginary park entrance"
                  />
                  <span className="field-hint">
                    An approximate fictional location is enough.
                  </span>
                </label>
                <div className="form-actions">
                  <span>Saved locally. Never sent to an authority.</span>
                  <Button type="submit">
                    Submit complaint <span aria-hidden="true">↗</span>
                  </Button>
                </div>
              </form>
              <section
                aria-live="polite"
                className="receipt"
                hidden
                id="receipt"
                tabIndex="-1"
              ></section>
            </section>
            <aside className="help-column">
              <div className="help-card">
                <span className="micro-label">BEFORE YOU SUBMIT</span>
                <h3>A little detail goes a long way.</h3>
                <ul>
                  <li>Explain one issue in each report.</li>
                  <li>Use an imaginary location.</li>
                  <li>Keep names, phone numbers and addresses out.</li>
                </ul>
              </div>
              <div className="help-card subtle">
                <h3>Already have a report?</h3>
                <p>
                  Use your tracking number to see the latest status and team
                  updates.
                </p>
                <a href="/demo/track">Track your complaint →</a>
              </div>
            </aside>
          </div>
        </div>
      </main>
    </Page>
  );
}
