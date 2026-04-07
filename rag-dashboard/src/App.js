import React from "react";
import {
  Bar,
  Radar
} from "react-chartjs-2";

import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  RadialLinearScale,
  PointElement,
  LineElement,
  Tooltip,
  Legend
} from "chart.js";

ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  RadialLinearScale,
  PointElement,
  LineElement,
  Tooltip,
  Legend
);

function App() {

  const metrics = {
    policy1: 0.85,
    policy2: 0.78,
    comparison: 0.92,
    retrieval: 0.80,
    answer: 0.83,
    overall: 0.84
  };

  const precision = 0.86;
  const recall = 0.81;
  const f1 = (2 * precision * recall / (precision + recall)).toFixed(2);

  const barData = {
    labels: ["Policy 1", "Policy 2", "Comparison", "Retrieval", "Answer", "Overall"],
    datasets: [
      {
        label: "Score",
        data: Object.values(metrics),
        backgroundColor: "#38bdf8"
      }
    ]
  };

  const radarData = {
    labels: ["Policy 1", "Policy 2", "Comparison", "Retrieval", "Answer", "Overall"],
    datasets: [
      {
        label: "Performance",
        data: Object.values(metrics),
        backgroundColor: "rgba(56, 189, 248, 0.2)",
        borderColor: "#38bdf8"
      }
    ]
  };

  return (
    <div style={{ background: "#0f172a", minHeight: "100vh", color: "white", padding: "20px" }}>

      <h1 style={{ textAlign: "center" }}>
        📊 Insurance RAG Evaluation Dashboard
      </h1>

      <div style={{
        display: "grid",
        gridTemplateColumns: "1fr 1fr",
        gap: "20px",
        marginTop: "30px"
      }}>

        <div style={cardStyle}>
          <h3>Accuracy Metrics</h3>
          <Bar data={barData} />
        </div>

        <div style={cardStyle}>
          <h3>System Performance</h3>
          <Radar data={radarData} />
        </div>

      </div>

      <div style={{ ...cardStyle, marginTop: "20px" }}>
        <h3>Performance Metrics</h3>

        <div style={{ display: "flex", justifyContent: "space-around", marginTop: "20px" }}>
          <Metric title="Precision" value={precision} />
          <Metric title="Recall" value={recall} />
          <Metric title="F1 Score" value={f1} />
        </div>
      </div>

    </div>
  );
}

const Metric = ({ title, value }) => (
  <div style={{
    background: "#334155",
    padding: "20px",
    borderRadius: "10px",
    width: "120px",
    textAlign: "center"
  }}>
    <h4>{title}</h4>
    <p style={{ fontSize: "20px" }}>{value}</p>
  </div>
);

const cardStyle = {
  background: "#1e293b",
  padding: "20px",
  borderRadius: "12px"
};

export default App;