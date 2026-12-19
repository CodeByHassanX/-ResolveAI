import { PanelsTopLeft } from "lucide-react";
import { Button } from "../../components/ui/button";
import Page from "../../components/Page";
import ComplaintOverview from "../../components/ComplaintOverview";

export default function StaffWorkspace() {
  return (
    <Page title="Staff workspace · ResolveAI">
      <main id="main">
        <div className="wrap page-wrap staff-page">
          <div className="page-heading staff-heading">
            <div>
              <p className="eyebrow">OPERATIONS / LOCAL DEMO</p>
              <h1>Staff workspace</h1>
              <p>Review the queue. Assign a team. Keep people informed.</p>
            </div>
            <span className="workspace-tag">
              <PanelsTopLeft size={17} />
              Staff access · Local only
            </span>
          </div>
          <section
            aria-labelledby="access-heading"
            className="surface staff-access"
          >
            <div>
              <h2 id="access-heading">Unlock your workspace</h2>
              <p>
                Use the local demo staff key. Your key stays in page memory.
              </p>
            </div>
            <form id="staff-login">
              <label>
                Local demo staff key
                <input
                  autoComplete="off"
                  dir="ltr"
                  id="staff-key"
                  placeholder="Enter your local staff key"
                  required
                  type="password"
                />
              </label>
              <Button type="submit">Load staff queue</Button>
              <button className="secondary" id="staff-lock" type="button">
                Lock workspace
              </button>
            </form>
          </section>
          <p className="error-message" id="demo-error" role="alert"></p>
          <p className="saved-message" id="staff-saved" role="status"></p>
          <ComplaintOverview />
          <div className="staff-layout">
            <section className="surface queue-panel">
              <div className="queue-heading">
                <div>
                  <p className="micro-label">COMPLAINT MANAGEMENT</p>
                  <h2>Complaint queue</h2>
                  <p aria-live="polite" id="staff-count">
                    Staff workspace locked.
                  </p>
                </div>
              </div>
              <div className="queue-filters">
                <label className="check">
                  <input id="unassigned-only" type="checkbox" /> Unassigned only
                </label>
                <label className="check">
                  <input id="pending-only" type="checkbox" /> Pending review
                  requests
                </label>
                <span
                  className="review-badge"
                  hidden
                  id="pending-count"
                  role="status"
                ></span>
              </div>
              <div className="queue-empty" id="queue-empty">
                <span aria-hidden="true">⊞</span>
                <h3>Your queue is private.</h3>
                <p>Unlock the workspace to review local demo complaints.</p>
              </div>
              <div className="table-wrap">
                <table>
                  <caption className="sr-only">
                    Local demo complaint queue
                  </caption>
                  <thead>
                    <tr>
                      <th scope="col">Complaint</th>
                      <th scope="col">Details</th>
                      <th scope="col">Category / location</th>
                      <th scope="col">Status</th>
                      <th scope="col">Team</th>
                      <th scope="col">Action</th>
                    </tr>
                  </thead>
                  <tbody id="staff-records"></tbody>
                </table>
              </div>
              <nav aria-label="Complaint queue pages" className="pagination">
                <button className="secondary" disabled id="staff-prev">
                  ← Previous
                </button>
                <span id="staff-page-info">No page loaded</span>
                <button className="secondary" disabled id="staff-next">
                  Next →
                </button>
              </nav>
            </section>
            <aside className="surface detail-panel">
              <div className="empty-state compact" id="selection-empty">
                <span aria-hidden="true" className="empty-icon">
                  ↗
                </span>
                <h2>A closer look.</h2>
                <p>
                  Select a complaint to review its details and update its
                  progress.
                </p>
              </div>
              <section hidden id="selected-detail" tabIndex="-1"></section>
              <form hidden id="decision-form">
                <h3>Review the resolution</h3>
                <label>
                  Decision
                  <select id="decision" required>
                    <option value="">Choose a decision</option>
                    <option value="Reopened">Reopen for review</option>
                    <option value="Not reopened">Keep resolved</option>
                  </select>
                </label>
                <label>
                  Public decision explanation
                  <textarea
                    dir="auto"
                    id="decision-note"
                    maxLength="500"
                    minLength="5"
                    placeholder="Explain why you chose this outcome."
                    required
                  ></textarea>
                </label>
                <p className="field-hint">
                  Visible to the tracking number holder. Use fictional details
                  only. Reopening also saves this explanation in progress
                  history.
                </p>
                <Button type="submit">Save review decision</Button>
              </form>
              <form hidden id="status-form">
                <h3>Update progress</h3>
                <p className="field-hint" hidden id="reopen-hint">
                  Moving this report to In review will also mark its pending
                  request Reopened.
                </p>
                <label>
                  Selected complaint
                  <input dir="ltr" id="selected-tracking" readOnly />
                </label>
                <label>
                  Next status<select id="new-status"></select>
                </label>
                <label>
                  Public status note
                  <textarea
                    dir="auto"
                    id="status-note"
                    maxLength="500"
                    minLength="5"
                    placeholder="Explain what changed…"
                    required
                  ></textarea>
                </label>
                <Button type="submit">Save status update</Button>
              </form>
              <form hidden id="assignment-form">
                <h3>Assign responsibility</h3>
                <input id="assignment-tracking" type="hidden" />
                <label>
                  Assign demo team
                  <select id="assigned-team">
                    <option value="">Unassigned</option>
                    <option>Waste Collection Demo Team</option>
                    <option>Road Maintenance</option>
                    <option>Street Lighting</option>
                    <option>General Services</option>
                  </select>
                </label>
                <label>
                  Public assignment reason
                  <textarea
                    dir="auto"
                    id="assignment-note"
                    maxLength="500"
                    minLength="5"
                    placeholder="Explain this assignment…"
                    required
                  ></textarea>
                </label>
                <button className="secondary" type="submit">
                  Save assignment
                </button>
              </form>
              <div id="assignment-history"></div>
              <p className="field-hint detail-footnote">
                All staff notes are visible to anyone holding the complaint’s
                tracking number. Teams are fictional; no real dispatch occurs.
              </p>
            </aside>
          </div>
        </div>
      </main>
    </Page>
  );
}
