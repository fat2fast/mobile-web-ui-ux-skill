import { useState } from "react";
import "./style.css";

const queue = [
  { id: "Demo-01", pickup: "09:10", bay: "North", status: "Missing label", canFlag: true },
  { id: "Demo-02", pickup: "09:30", bay: "East", status: "Ready", canFlag: false },
  { id: "Demo-03", pickup: "09:40", bay: "South", status: "Ready", canFlag: true },
];

export default function DispatchQueue() {
  const [flagged, setFlagged] = useState([]);

  function toggle(id) {
    setFlagged((ids) => ids.includes(id)
      ? ids.filter((key) => key !== id)
      : [...ids, id]);
  }

  return (
    <main>
      <h1>Morning dispatch</h1>
      <p aria-live="polite">{flagged.length} flagged</p>
      <div className="queue">
        <table>
          <caption>Orders awaiting pickup</caption>
          <thead>
            <tr>
              <th scope="col">Order</th>
              <th scope="col">Pickup</th>
              <th scope="col">Bay</th>
              <th scope="col">Status</th>
              <th scope="col">Follow-up</th>
            </tr>
          </thead>
          <tbody>
            {queue.map(({ id, pickup, bay, status, canFlag }) => (
              <tr key={id}>
                <th scope="row">{id}</th>
                <td>{pickup}</td>
                <td>{bay}</td>
                <td>{status}</td>
                <td>
                  <button
                    type="button"
                    aria-label={`Follow up on ${id}`}
                    aria-pressed={flagged.includes(id)}
                    disabled={!canFlag}
                    onClick={() => toggle(id)}
                  >
                    Follow up
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </main>
  );
}
