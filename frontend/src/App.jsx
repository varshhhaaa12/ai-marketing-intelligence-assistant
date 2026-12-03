
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { useState } from "react";
import "./App.css";

import {
  Chart as ChartJS,
  ArcElement,
  BarElement,
  CategoryScale,
  LinearScale,
  Tooltip,
  Legend
} from "chart.js";

import { Doughnut, Bar } from "react-chartjs-2";

ChartJS.register(
  ArcElement,
  BarElement,
  CategoryScale,
  LinearScale,
  Tooltip,
  Legend
);

function App() {
  const [url, setUrl] = useState("");
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const [websiteA, setWebsiteA] = useState("");
  const [websiteB, setWebsiteB] = useState("");
  const [comparison, setComparison] = useState(null);
  const [compareLoading, setCompareLoading] = useState(false);
  const [compareError, setCompareError] = useState("");

  const [downloadLoading, setDownloadLoading] = useState(false);
  const [downloadError, setDownloadError] = useState("");

  const analyzeWebsite = async () => {
    if (!url.trim()) {
      setError("Please enter a website URL");
      return;
    }

    try {
      setLoading(true);
      setError("");
      setResults(null);
      setDownloadError("");

      const response = await fetch(
        "http://127.0.0.1:8000/api/audit",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json"
          },
          body: JSON.stringify({ url })
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Website analysis failed");
      }

      setResults(data);
    } catch (err) {
      setError(err.message || "Something went wrong");
    } finally {
      setLoading(false);
    }
  };

  const compareWebsites = async () => {
    if (!websiteA.trim() || !websiteB.trim()) {
      setCompareError("Please enter both website URLs.");
      return;
    }

    if (websiteA.trim() === websiteB.trim()) {
      setCompareError("Please enter two different website URLs.");
      return;
    }

    try {
      setCompareLoading(true);
      setCompareError("");
      setComparison(null);

      const response = await fetch(
        "http://127.0.0.1:8000/api/compare",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json"
          },
          body: JSON.stringify({
            website_a: websiteA,
            website_b: websiteB
          })
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Website comparison failed.");
      }

      setComparison(data);
    } catch (err) {
      setCompareError(
        err.message || "Something went wrong during comparison."
      );
    } finally {
      setCompareLoading(false);
    }
  };

  const downloadPDF = async () => {
    if (!results) {
      setDownloadError("Please analyze a website first.");
      return;
    }

    try {
      setDownloadLoading(true);
      setDownloadError("");

      const response = await fetch(
        "http://127.0.0.1:8000/api/audit/pdf",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json"
          },
          body: JSON.stringify({ results })
        }
      );

      if (!response.ok) {
        let message = "PDF generation failed.";

        try {
          const data = await response.json();
          message = data.detail || message;
        } catch {
          // Keep default message.
        }

        throw new Error(message);
      }

      const blob = await response.blob();
      const downloadUrl = window.URL.createObjectURL(blob);

      const link = document.createElement("a");
      link.href = downloadUrl;
      link.download = "SEO_Audit_Report.pdf";

      document.body.appendChild(link);
      link.click();
      link.remove();

      window.URL.revokeObjectURL(downloadUrl);
    } catch (err) {
      setDownloadError(
        err.message || "Could not download PDF report."
      );
    } finally {
      setDownloadLoading(false);
    }
  };

  const audit = results?.audit || {};
  const seo = results?.seo_analysis || {};

  const score = Number(seo.seo_score ?? 0);
  const maxScore = Number(seo.max_score ?? 100);

  const safeScore = Number.isFinite(score) ? score : 0;
  const safeMaxScore =
    Number.isFinite(maxScore) && maxScore > 0 ? maxScore : 100;

  const scorePercentage = Math.min(
    100,
    Math.max(0, (safeScore / safeMaxScore) * 100)
  );

  const h1Headings = Array.isArray(audit.h1_headings)
    ? audit.h1_headings
    : [];

  const internalLinks = Array.isArray(audit.internal_links)
    ? audit.internal_links
    : [];

  const externalLinks = Array.isArray(audit.external_links)
    ? audit.external_links
    : [];

  const brokenLinks = Array.isArray(audit.broken_internal_links)
    ? audit.broken_internal_links
    : [];

  const brokenLinksCount =
    audit.broken_internal_links_count ?? brokenLinks.length;

  const chartData = {
    labels: ["Completed", "Remaining"],
    datasets: [
      {
        data: [
          safeScore,
          Math.max(0, safeMaxScore - safeScore)
        ],
        backgroundColor: ["#2563eb", "#e5e7eb"],
        borderWidth: 0
      }
    ]
  };

  const chartOptions = {
    cutout: "75%",
    plugins: {
      legend: {
        position: "bottom"
      }
    }
  };

  const linksChartData = {
    labels: ["Internal Links", "External Links"],
    datasets: [
      {
        data: [internalLinks.length, externalLinks.length],
        backgroundColor: ["#2563eb", "#f59e0b"],
        borderWidth: 0
      }
    ]
  };

  const linksChartOptions = {
    cutout: "65%",
    plugins: {
      legend: {
        position: "bottom"
      }
    }
  };

  const comparisonChartData = comparison
    ? {
        labels: ["Website A", "Website B"],
        datasets: [
          {
            label: "SEO Score",
            data: [
              comparison.website_a.seo_score,
              comparison.website_b.seo_score
            ],
            backgroundColor: ["#2563eb", "#f59e0b"],
            borderRadius: 8
          }
        ]
      }
    : null;

  const comparisonChartOptions = {
    responsive: true,
    maintainAspectRatio: true,
    scales: {
      y: {
        beginAtZero: true,
        max: 100,
        title: {
          display: true,
          text: "SEO Score"
        }
      }
    },
    plugins: {
      legend: {
        display: false
      }
    }
  };

  const comparisonMetricLabels = {
    title_length: "Title Length",
    meta_description_length: "Meta Description Length",
    h1_count: "H1 Headings",
    internal_links_count: "Internal Links",
    external_links_count: "External Links",
    image_count: "Total Images",
    images_with_alt: "Images With Alt Text",
    images_without_alt: "Images Without Alt Text"
  };

  const auditItems = [
    {
      label: "HTTP Status",
      value: audit.http_status ?? "N/A",
      good: audit.http_status === 200
    },
    {
      label: "Title Length",
      value: audit.title_length ?? "N/A",
      good:
        typeof audit.title_length === "number" &&
        audit.title_length >= 30 &&
        audit.title_length <= 60
    },
    {
      label: "Meta Description",
      value: audit.meta_description_length ?? "N/A",
      good:
        typeof audit.meta_description_length === "number" &&
        audit.meta_description_length >= 120 &&
        audit.meta_description_length <= 160
    },
    {
      label: "H1 Headings",
      value: h1Headings.length,
      good: h1Headings.length === 1
    },
    {
      label: "Internal Links",
      value: internalLinks.length,
      good: internalLinks.length > 0
    },
    {
      label: "External Links",
      value: externalLinks.length,
      good: externalLinks.length > 0
    },
    {
      label: "Broken Internal Links",
      value: brokenLinksCount,
      good: brokenLinksCount === 0
    }
  ];

  return (
    <div className="app">
      <header className="navbar">
        <div>
          <h2>AI Marketing Intelligence</h2>
          <p>AI-powered Website SEO Analysis Platform</p>
        </div>
      </header>

      <main className="container">
        <section className="hero">
          <h1>Improve Your Website SEO Performance</h1>

          <p>
            Analyze your website and get intelligent SEO recommendations.
          </p>

          <div className="search-box">
            <input
              type="text"
              placeholder="Enter website URL (https://example.com)"
              value={url}
              onChange={(e) => setUrl(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter" && !loading) {
                  analyzeWebsite();
                }
              }}
            />

            <button onClick={analyzeWebsite} disabled={loading}>
              {loading ? "Analyzing..." : "Analyze Website"}
            </button>
          </div>

          {error && <p className="error">{error}</p>}
        </section>

        {/* Competitor Comparison */}
        <section className="section-card">
          <h2>Competitor Website Comparison</h2>

          <p>
            Compare the SEO performance of your website with a competitor.
          </p>

          <div className="search-box">
            <input
              type="text"
              placeholder="First website URL"
              value={websiteA}
              onChange={(e) => setWebsiteA(e.target.value)}
            />

            <input
              type="text"
              placeholder="Competitor website URL"
              value={websiteB}
              onChange={(e) => setWebsiteB(e.target.value)}
            />

            <button onClick={compareWebsites} disabled={compareLoading}>
              {compareLoading ? "Comparing..." : "Compare Websites"}
            </button>
          </div>

          {compareError && <p className="error">{compareError}</p>}

          {compareLoading && (
            <div className="loading">
              Comparing both websites. Please wait...
            </div>
          )}

          {comparison && (
            <div className="comparison-results">
              <h3>Comparison Results</h3>

              <div className="stats-grid">
                <div className="stat-card">
                  <h3>Website A</h3>
                  <p>{comparison.website_a.url}</p>
                  <div className="stat-value">
                    {comparison.website_a.seo_score}/
                    {comparison.website_a.max_score}
                  </div>
                </div>

                <div className="stat-card">
                  <h3>Website B</h3>
                  <p>{comparison.website_b.url}</p>
                  <div className="stat-value">
                    {comparison.website_b.seo_score}/
                    {comparison.website_b.max_score}
                  </div>
                </div>
              </div>

              <div className="section-card">
                <h3>Comparison Result</h3>

                <h2>
                  {comparison.comparison.winner === "Tie"
                    ? "Both websites have equal SEO scores."
                    : `Higher SEO score: ${comparison.comparison.winner}`}
                </h2>

                <p>{comparison.comparison.result}</p>

                <p>
                  Score difference:{" "}
                  <strong>
                    {comparison.comparison.score_difference} points
                  </strong>
                </p>
              </div>

              <div className="section-card">
                <h3>SEO Score Comparison</h3>

                <div style={{ maxWidth: "600px", margin: "auto" }}>
                  <Bar
                    data={comparisonChartData}
                    options={comparisonChartOptions}
                  />
                </div>
              </div>

              <div className="section-card">
                <h3>Detailed SEO Metrics Comparison</h3>

                <div style={{ overflowX: "auto" }}>
                  <table
                    style={{
                      width: "100%",
                      borderCollapse: "collapse",
                      textAlign: "left"
                    }}
                  >
                    <thead>
                      <tr>
                        <th style={{ padding: "12px" }}>SEO Metric</th>
                        <th style={{ padding: "12px" }}>Website A</th>
                        <th style={{ padding: "12px" }}>Website B</th>
                      </tr>
                    </thead>

                    <tbody>
                      {Object.entries(
                        comparison.comparison.metrics
                      ).map(([key, values]) => (
                        <tr key={key}>
                          <td style={{ padding: "12px" }}>
                            {comparisonMetricLabels[key] || key}
                          </td>
                          <td style={{ padding: "12px" }}>
                            {values.website_a}
                          </td>
                          <td style={{ padding: "12px" }}>
                            {values.website_b}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>

              <div className="section-card ai-card">
                <h2>Gemini AI Competitor Insights</h2>

                <div className="ai-content">
                  <ReactMarkdown remarkPlugins={[remarkGfm]}>
                    {comparison.ai_insights || "No AI insights available."}
                  </ReactMarkdown>
                </div>
              </div>
            </div>
          )}
        </section>

        {loading && (
          <div className="loading">
            Analyzing website. Please wait...
          </div>
        )}

        {/* SEO Dashboard */}
        {results && (
          <section className="dashboard">
            <div className="dashboard-heading">
              <div>
                <h2>SEO Analysis Dashboard</h2>
                <p>{results.website || audit.url || url}</p>
              </div>

              <span className="success-badge">Analysis Completed</span>
            </div>

            {/* PDF Download */}
            <div className="section-card">
              <h3>Download Your SEO Report</h3>

              <p>
                Generate a PDF containing your SEO score, website audit
                details and Gemini AI recommendations.
              </p>

              <button onClick={downloadPDF} disabled={downloadLoading}>
                {downloadLoading
                  ? "Generating PDF..."
                  : "Download PDF Report"}
              </button>

              {downloadError && (
                <p className="error">{downloadError}</p>
              )}
            </div>

            {/* Summary Cards */}
            <div className="stats-grid">
              <div className="stat-card score-card">
                <h3>SEO Score</h3>

                <div
                  className="score-circle"
                  style={{ "--score": `${scorePercentage}%` }}
                >
                  <div className="score-inner">
                    <strong>{safeScore}</strong>
                    <span>/{safeMaxScore}</span>
                  </div>
                </div>

                <p>Overall SEO performance</p>
              </div>

              <div className="stat-card">
                <h3>HTTP Status</h3>
                <div className="stat-value">
                  {audit.http_status ?? "N/A"}
                </div>
                <p>Website response status</p>
              </div>

              <div className="stat-card">
                <h3>Internal Links</h3>
                <div className="stat-value">{internalLinks.length}</div>
                <p>Links within the website</p>
              </div>

              <div className="stat-card">
                <h3>External Links</h3>
                <div className="stat-value">{externalLinks.length}</div>
                <p>Links to other websites</p>
              </div>

              <div className="stat-card">
                <h3>H1 Headings</h3>
                <div className="stat-value">{h1Headings.length}</div>
                <p>Main headings detected</p>
              </div>

              <div className="stat-card">
                <h3>Broken Internal Links</h3>
                <div
                  className="stat-value"
                  style={{
                    color: brokenLinksCount > 0 ? "#dc2626" : "#16a34a"
                  }}
                >
                  {brokenLinksCount}
                </div>
                <p>
                  {brokenLinksCount > 0
                    ? "Links requiring attention"
                    : "No broken links found"}
                </p>
              </div>
            </div>

            {/* SEO Score Chart */}
            <div className="section-card">
              <h2>SEO Performance Chart</h2>

              <div style={{ width: "250px", margin: "auto" }}>
                <Doughnut data={chartData} options={chartOptions} />
              </div>
            </div>

            {/* Link Chart */}
            <div className="section-card">
              <h2>Internal vs External Links Analysis</h2>

              <div
                style={{
                  width: "300px",
                  maxWidth: "100%",
                  margin: "auto"
                }}
              >
                <Doughnut
                  data={linksChartData}
                  options={linksChartOptions}
                />
              </div>

              <div className="audit-grid">
                <div>
                  <h4>Internal Links</h4>
                  <p>{internalLinks.length}</p>
                </div>

                <div>
                  <h4>External Links</h4>
                  <p>{externalLinks.length}</p>
                </div>
              </div>
            </div>

            {/* Broken Internal Links Analysis */}
            <div className="section-card">
              <h2>Broken Internal Links Analysis</h2>

              <p>
                The crawler checks internal links and identifies URLs
                returning HTTP errors or request failures.
              </p>

              <div className="audit-grid">
                <div>
                  <h4>Total Broken Links</h4>
                  <p
                    style={{
                      color: brokenLinksCount > 0 ? "#dc2626" : "#16a34a",
                      fontSize: "28px",
                      fontWeight: "bold"
                    }}
                  >
                    {brokenLinksCount}
                  </p>
                </div>

                <div>
                  <h4>Link Health</h4>
                  <p>
                    {brokenLinksCount === 0
                      ? "All checked internal links are healthy"
                      : "Some internal links need attention"}
                  </p>
                </div>
              </div>

              {brokenLinks.length > 0 ? (
                <div style={{ overflowX: "auto", marginTop: "20px" }}>
                  <table
                    style={{
                      width: "100%",
                      borderCollapse: "collapse",
                      textAlign: "left"
                    }}
                  >
                    <thead>
                      <tr>
                        <th style={{ padding: "12px" }}>Broken URL</th>
                        <th style={{ padding: "12px" }}>HTTP Status</th>
                        <th style={{ padding: "12px" }}>Found On</th>
                      </tr>
                    </thead>

                    <tbody>
                      {brokenLinks.map((item, index) => (
                        <tr key={`${item.url}-${index}`}>
                          <td
                            style={{
                              padding: "12px",
                              overflowWrap: "anywhere"
                            }}
                          >
                            <a
                              href={item.url}
                              target="_blank"
                              rel="noreferrer"
                            >
                              {item.url}
                            </a>
                          </td>

                          <td style={{ padding: "12px" }}>
                            {item.status_code ?? "Request failed"}
                          </td>

                          <td
                            style={{
                              padding: "12px",
                              overflowWrap: "anywhere"
                            }}
                          >
                            {item.found_on || "Not available"}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>

                  {brokenLinks.some((item) => item.error) && (
                    <div style={{ marginTop: "15px" }}>
                      <h4>Additional Error Details</h4>
                      {brokenLinks
                        .filter((item) => item.error)
                        .map((item, index) => (
                          <p key={index}>
                            <strong>{item.url}:</strong> {item.error}
                          </p>
                        ))}
                    </div>
                  )}
                </div>
              ) : (
                <p style={{ color: "#16a34a", marginTop: "15px" }}>
                  ✓ No broken internal links were detected.
                </p>
              )}
            </div>

            {/* Website Audit Overview */}
            <div className="section-card">
              <h2>Website Audit Overview</h2>

              <div className="audit-grid">
                <div>
                  <h4>Page Title</h4>
                  <p>{audit.title || "Not available"}</p>
                  <small>Length: {audit.title_length ?? "N/A"}</small>
                </div>

                <div>
                  <h4>Meta Description</h4>
                  <p>{audit.meta_description || "Not available"}</p>
                  <small>
                    Length: {audit.meta_description_length ?? "N/A"}
                  </small>
                </div>
              </div>
            </div>

            {/* SEO Health Checks */}
            <div className="section-card">
              <h2>SEO Health Checks</h2>

              <div className="checks-grid">
                {auditItems.map((item) => (
                  <div className="check-item" key={item.label}>
                    <span>{item.good ? "✓" : "!"}</span>

                    <div>
                      <strong>{item.label}</strong>
                      <p>{item.value}</p>
                    </div>

                    <span className={item.good ? "good" : "warning"}>
                      {item.good ? "Good" : "Review"}
                    </span>
                  </div>
                ))}
              </div>
            </div>

            {/* H1 Headings */}
            <div className="section-card">
              <h2>Detected H1 Headings</h2>

              {h1Headings.length > 0 ? (
                <ul>
                  {h1Headings.map((heading, index) => (
                    <li key={index}>{heading}</li>
                  ))}
                </ul>
              ) : (
                <p>No H1 headings detected.</p>
              )}
            </div>

            {/* AI Recommendations */}
            <div className="section-card ai-card">
              <h2>Gemini AI Recommendations</h2>

              <div className="ai-content">
                <ReactMarkdown remarkPlugins={[remarkGfm]}>
                  {results.ai_recommendations ||
                    "No AI recommendations available."}
                </ReactMarkdown>
              </div>
            </div>
          </section>
        )}
      </main>

      <footer>
        AI Marketing Intelligence Assistant | Powered by Gemini AI
      </footer>
    </div>
  );
}

export default App;
