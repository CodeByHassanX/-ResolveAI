import Page from "../components/Page";

export default function Home() {
  return (
    <Page title="A clearer path · ResolveAI">
      <main id="main">
        <section className="hero wrap">
          <div className="hero-copy">
            <p className="eyebrow">
              <span></span> COMPLAINTS, WITH CLARITY
            </p>
            <h1>
              A clearer path
              <br />
              from report
              <br />
              to <em>resolution.</em>
            </h1>
            <p className="hero-description">
              Raise a concern. Follow its progress. See what happens next—all in
              one simple, transparent workflow.
            </p>
            <div className="button-row">
              <a className="button" href="/demo/submit">
                Submit a complaint <span aria-hidden="true">↗</span>
              </a>
              <a className="button secondary" href="/demo/track">
                Track a complaint
              </a>
            </div>
            <p className="hero-caption">
              Start with our fictional Lahore waste-collection pilot.
            </p>
          </div>
          <div
            aria-label="Illustrative demo complaint journey"
            className="journey-visual"
          >
            <div className="visual-top">
              <span className="eyebrow">A LITTLE MORE VISIBILITY</span>
              <span className="live-dot">DEMO PREVIEW</span>
            </div>
            <div aria-hidden="true" className="map-art">
              <div className="map-road road-one"></div>
              <div className="map-road road-two"></div>
              <div className="map-road road-three"></div>
              <span className="map-pin">●</span>
              <span className="map-label">Fictional Lahore Demo Area</span>
            </div>
            <div className="preview-card">
              <div aria-hidden="true" className="preview-icon">
                ↗
              </div>
              <div>
                <p className="micro-label">ILLUSTRATIVE COMPLAINT</p>
                <h3>Waste not collected</h3>
                <p>Fictional location · Lahore</p>
              </div>
              <span className="status-pill status-review">In review</span>
            </div>
            <div className="preview-progress">
              <span className="complete">
                ✓<small>Submitted</small>
              </span>
              <i></i>
              <span className="current">
                2<small>In review</small>
              </span>
              <i></i>
              <span>
                3<small>In progress</small>
              </span>
              <i></i>
              <span>
                4<small>Resolved</small>
              </span>
            </div>
            <p className="visual-caption">
              An example journey, not a live service request.
            </p>
          </div>
        </section>
        <section className="wrap home-notice">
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
        </section>
        <section className="wrap how-section">
          <div className="section-heading">
            <div>
              <p className="eyebrow">SIMPLE BY DESIGN</p>
              <h2>Know the next step.</h2>
            </div>
            <p>
              From the first report to the latest update,
              <br />
              keep the important details in view.
            </p>
          </div>
          <div className="step-grid">
            <article className="step-card">
              <span className="step-number">01 / REPORT</span>
              <h3>Tell us what happened.</h3>
              <p>
                Choose a demo category and describe the issue. A fictional
                landmark helps staff understand the location.
              </p>
              <a href="/demo/submit">
                Create a report <span aria-hidden="true">→</span>
              </a>
            </article>
            <article className="step-card">
              <span className="step-number">02 / FOLLOW</span>
              <h3>Keep your number.</h3>
              <p>
                Your private tracking number opens your complaint and its
                updates. Save it somewhere safe.
              </p>
              <a href="/demo/track">
                Check progress <span aria-hidden="true">→</span>
              </a>
            </article>
            <article className="step-card">
              <span className="step-number">03 / REVIEW</span>
              <h3>Make progress visible.</h3>
              <p>
                Demo staff review reports, assign a fictional team and explain
                each status change.
              </p>
              <a href="/demo/staff">
                Open staff workspace <span aria-hidden="true">→</span>
              </a>
            </article>
          </div>
        </section>
      </main>
    </Page>
  );
}
