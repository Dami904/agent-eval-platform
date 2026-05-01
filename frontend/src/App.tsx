import { useState, useEffect } from 'react'
import './App.css'

// This tells TypeScript what our database records look like
interface BenchmarkResult {
  id: number;
  agent_model: string;
  is_pass: boolean;
  ai_answer: string;
  timestamp: string;
}

function App() {
  const [results, setResults] = useState<BenchmarkResult[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  
  // NEW: State to track which model is selected in the dropdown
  const [selectedModel, setSelectedModel] = useState("llama-3.1-8b-instant");

  const fetchResults = async () => {
    try {
      const response = await fetch('http://127.0.0.1:8000/results');
      const data = await response.json();
      setResults(data);
    } catch (error) {
      console.error("Error fetching results:", error);
    }
  };

  useEffect(() => {
    fetchResults();
  }, []);

  const runBenchmark = async () => {
    setIsLoading(true);
    try {
      // UPDATED: We are now sending the selected model in the body!
      const response = await fetch('http://127.0.0.1:8000/run-benchmark', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ model_name: selectedModel }),
      });
      if (response.ok) {
        await fetchResults();
      }
    } catch (error) {
      console.error("Error running benchmark:", error);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="container">
      <header className="header">
        <h1>AI Agent Evaluation Platform</h1>
        <p>Automated reasoning and accuracy testing for LLMs.</p>
      </header>

      <main>
        {/* UPDATED: We added the select dropdown next to the button */}
        <section className="control-panel" style={{ display: 'flex', gap: '1rem', alignItems: 'center' }}>
          <select 
            value={selectedModel} 
            onChange={(e) => setSelectedModel(e.target.value)}
            style={{ padding: '1rem', borderRadius: '8px', border: 'none', backgroundColor: '#1e293b', color: 'white', fontSize: '1rem' }}
          >
            <option value="llama-3.1-8b-instant">Llama 3.1 (8B)</option>
            <option value="llama-3.3-70b-versatile">Llama 3.3 (70B)</option>
            <option value="openai/gpt-oss-20b">GPT OSS (20B)</option>
            <option value="qwen/qwen3-32b">Qwen 3 (32B)</option>
          </select>

          <button 
            onClick={runBenchmark} 
            disabled={isLoading}
            className={isLoading ? 'loading-btn' : 'run-btn'}
          >
            {isLoading ? '🤖 AI is thinking...' : '🚀 Run Benchmark'}
          </button>
        </section>

        <section className="leaderboard">
          {/* ... the rest of your table code remains exactly the same ... */}
          <h2>Evaluation History</h2>
          <div className="table-container">
            <table>
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Model</th>
                  <th>Result</th>
                  <th>AI Answer</th>
                </tr>
              </thead>
              <tbody>
                {results.length === 0 ? (
                  <tr><td colSpan={4} className="empty-state">No evaluations run yet.</td></tr>
                ) : (
                  results.map((run) => (
                    <tr key={run.id}>
                      <td>#{run.id}</td>
                      <td>{run.agent_model}</td>
                      <td>
                        <span className={run.is_pass ? 'badge pass' : 'badge fail'}>
                          {run.is_pass ? 'PASS ✅' : 'FAIL ❌'}
                        </span>
                      </td>
                      <td className="answer-cell">{run.ai_answer}</td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </section>
      </main>
    </div>
  )
}

export default App