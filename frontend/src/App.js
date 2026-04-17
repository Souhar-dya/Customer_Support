import React, { useState } from 'react';

function App() {
  const [query, setQuery] = useState('');
  const [mode, setMode] = useState('Strict');
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setResult(null);

    try {
      const res = await fetch('http://localhost:8001/api/support', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query, mode })
      });
      const data = await res.json();
      setResult(data);
    } catch (err) {
      console.error("Error connecting to backend", err);
      setResult({ response: "Error reaching the backend server.", retrieved_docs: [] });
    }
    
    setLoading(false);
  };

  return (
    <div style={{ maxWidth: '600px', margin: '0 auto', padding: '20px', fontFamily: 'sans-serif' }}>
      <h1>AI Support Assistant</h1>
      
      <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '15px' }}>
        <textarea 
          rows="4"
          placeholder="Enter customer complaint here (e.g., 'My product arrived late and damaged. Can I get a refund?')"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          required
          style={{ width: '100%', padding: '10px' }}
        />
        
        <div>
          <label style={{ marginRight: '10px' }}>Response Mode: </label>
          <select value={mode} onChange={(e) => setMode(e.target.value)} style={{ padding: '5px' }}>
            <option value="Strict">Strict (Policy-focused)</option>
            <option value="Friendly">Friendly (Empathetic)</option>
          </select>
        </div>
        
        <button type="submit" disabled={loading} style={{ padding: '10px', backgroundColor: '#007bff', color: 'white', border: 'none', cursor: 'pointer' }}>
          {loading ? 'Generating...' : 'Get Response'}
        </button>
      </form>

      {result && (
        <div style={{ marginTop: '30px', textAlign: 'left' }}>
          <h3>AI Response:</h3>
          <div style={{ padding: '15px', backgroundColor: '#f0f8ff', borderLeft: '5px solid #007bff' }}>
            {result.response}
          </div>

          {result.retrieved_docs && result.retrieved_docs.length > 0 && (
            <div style={{ marginTop: '20px' }}>
              <h4>Retrieved Policy Documents:</h4>
              <ul style={{ fontSize: '0.9em', color: '#555' }}>
                {result.retrieved_docs.map((doc, idx) => (
                  <li key={idx}><strong>{doc.title}</strong>: {doc.content}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

export default App;
